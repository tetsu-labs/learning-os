package dev.tetsu.taskapi;
import java.sql.*;
import java.util.UUID;
import java.util.concurrent.*;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class ReferenceMigrationTest {
 @Test void migrateAndRace() throws Exception {
  String url="jdbc:h2:mem:migration"+UUID.randomUUID().toString().replace("-","")+";DB_CLOSE_DELAY=-1";
  Flyway.configure().dataSource(url,"sa","").target("1").load().migrate();
  try(Connection c=DriverManager.getConnection(url,"sa","");Statement s=c.createStatement()){
   s.executeUpdate("INSERT INTO tasks(title,completed) VALUES('日本語',TRUE)");
  }
  Flyway.configure().dataSource(url,"sa","").load().migrate();
  try(Connection c=DriverManager.getConnection(url,"sa","");Statement s=c.createStatement();ResultSet rs=s.executeQuery("SELECT * FROM tasks")){
   assertTrue(rs.next());assertEquals("日本語",rs.getString("title"));assertTrue(rs.getBoolean("completed"));assertNull(rs.getDate("due_date"));assertEquals("legacy",rs.getString("owner_id"));
   String key=java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest("日本語".getBytes(java.nio.charset.StandardCharsets.UTF_8)));
   assertEquals(key,rs.getString("title_key"));assertFalse(rs.next());
  }
  var pool=Executors.newFixedThreadPool(2);
  var gate=new CountDownLatch(1);
  Callable<Integer> insert=()->{try(Connection c=DriverManager.getConnection(url,"sa","");PreparedStatement s=c.prepareStatement("INSERT INTO tasks(title,owner_id,title_key) VALUES(?,?,?)")){
   s.setString(1,"race");s.setString(2,"alice");s.setString(3,"0".repeat(64));gate.await(10,TimeUnit.SECONDS);
   try{return s.executeUpdate()==1?201:500;}catch(SQLException e){if("23505".equals(e.getSQLState()))return 409;throw e;}
  }};
  try{var a=pool.submit(insert);var b=pool.submit(insert);gate.countDown();assertEquals(java.util.List.of(201,409),java.util.stream.Stream.of(a.get(15,TimeUnit.SECONDS),b.get(15,TimeUnit.SECONDS)).sorted().toList());}finally{pool.shutdownNow();}
 }
}
