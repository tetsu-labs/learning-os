package dev.tetsu.taskapi;
import java.time.LocalDate;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
// Isolated executable reference for domain rules, not a REST implementation.
class RefactoringReferenceTest {
 record Task(long id,String title,boolean completed,LocalDate due,String owner){}
 static class Store {
  private final Map<Long,Task> rows=new HashMap<>();
  synchronized Task add(long id,String title,String owner){
   validate(title); if(rows.values().stream().anyMatch(t->t.owner().equals(owner)&&t.title().equals(title))) throw new IllegalStateException("duplicate");
   Task t=new Task(id,title,false,null,owner); rows.put(id,t);return t;
  }
  static void validate(String title){if(title==null||title.isBlank()||title.length()>200)throw new IllegalArgumentException("title");}
  Task get(long id,String owner){Task t=rows.get(id);if(t==null||!t.owner().equals(owner))throw new NoSuchElementException();return t;}
  synchronized Task rename(long id,String title,String owner){validate(title);Task t=get(id,owner);if(rows.values().stream().anyMatch(x->x.id()!=id&&x.owner().equals(owner)&&x.title().equals(title)))throw new IllegalStateException("duplicate");Task n=new Task(id,title,t.completed(),t.due(),owner);rows.put(id,n);return n;}
  List<Task> search(String owner,Boolean completed,int page,int size,String sort,boolean desc){
   if(page<0||size<1||size>100)throw new IllegalArgumentException("page");
   Comparator<Task> cmp=switch(sort){case "id"->Comparator.comparingLong(Task::id);case "title"->Comparator.comparing(Task::title);default->throw new IllegalArgumentException("sort");};
   if(desc)cmp=cmp.reversed();
   return rows.values().stream().filter(t->t.owner().equals(owner)&&(completed==null||t.completed()==completed)).sorted(cmp.thenComparingLong(Task::id)).skip((long)page*size).limit(size).toList();
  }
 }
 @Test void rename(){Store s=new Store();s.add(1,"old","a");assertEquals("new",s.rename(1,"new","a").title());assertThrows(IllegalArgumentException.class,()->s.rename(1," ","a"));assertThrows(NoSuchElementException.class,()->s.rename(2,"x","a"));}
 @Test void filter(){Store s=new Store();s.add(1,"a","a");assertEquals(1,s.search("a",false,0,10,"id",false).size());assertTrue(s.search("a",true,0,10,"id",false).isEmpty());assertEquals(1,s.search("a",null,0,10,"id",false).size());}
 @Test void paging(){Store s=new Store();s.add(1,"a","a");assertTrue(s.search("a",null,1,1,"id",false).isEmpty());assertThrows(IllegalArgumentException.class,()->s.search("a",null,0,101,"id",false));}
 @Test void sorting(){Store s=new Store();s.add(1,"z","a");s.add(2,"a","a");assertEquals(2L,s.search("a",null,0,10,"title",false).get(0).id());assertEquals(1L,s.search("a",null,0,10,"title",true).get(0).id());assertThrows(IllegalArgumentException.class,()->s.search("a",null,0,10,"bad",false));}
 @Test void date(){assertEquals(LocalDate.of(2027,1,1),LocalDate.parse("2027-01-01"));assertThrows(java.time.format.DateTimeParseException.class,()->LocalDate.parse("2027-02-30"));}
 @Test void duplicate(){Store s=new Store();s.add(1,"a","a");assertThrows(IllegalStateException.class,()->s.add(2,"a","a"));}
 @Test void owner(){Store s=new Store();s.add(1,"a","a");assertThrows(NoSuchElementException.class,()->s.get(1,"b"));assertTrue(s.search("b",null,0,10,"id",false).isEmpty());}
}
