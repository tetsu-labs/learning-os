package dev.tetsu.taskapi;
import java.sql.*;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;
class CurriculumSqlTest {
 Connection db;
 @BeforeEach void setup() throws SQLException {
 db=DriverManager.getConnection("jdbc:h2:mem:curriculum");
 try(Statement s=db.createStatement()){
 s.execute("CREATE TABLE tasks(id BIGINT PRIMARY KEY,title VARCHAR(200),completed BOOLEAN)");
 s.execute("INSERT INTO tasks VALUES(1,'Java',FALSE),(2,'SQL',TRUE)");
 }}
 @AfterEach void close() throws SQLException {db.close();}
 void count(String sql,int expected) throws SQLException {
 try(Statement s=db.createStatement();ResultSet r=s.executeQuery(sql)){int n=0;while(r.next())n++;assertEquals(expected,n);}
 }
 void value(String sql,String expected) throws SQLException {
 try(Statement s=db.createStatement();ResultSet r=s.executeQuery(sql)){assertTrue(r.next());assertEquals(expected,r.getString(1));assertFalse(r.next());}
 }
 @Test void q36() throws SQLException {count("SELECT * FROM tasks",2);}
 @Test void q37() throws SQLException {count("SELECT * FROM tasks WHERE completed = FALSE",1);}
 @Test void q38() throws SQLException {value("SELECT title FROM tasks WHERE id=1","Java");}
 @Test void q39() throws SQLException {value("SELECT COUNT(*) FROM tasks","2");}
 @Test void q40() throws SQLException {value("SELECT COUNT(*) FROM tasks WHERE completed=TRUE","1");}
}
