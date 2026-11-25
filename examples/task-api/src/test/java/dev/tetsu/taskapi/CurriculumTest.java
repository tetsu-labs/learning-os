package dev.tetsu.taskapi;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class CurriculumTest {
 @Test void q1(){ assertEquals("5", String.valueOf(2+3)); }
 @Test void q2(){ assertEquals("3", String.valueOf(7/2)); }
 @Test void q3(){ assertEquals("1", String.valueOf(7%2)); }
 @Test void q4(){ assertEquals("true", String.valueOf(3>2)); }
 @Test void q5(){ assertEquals("false", String.valueOf(true && false)); }
 @Test void q6(){ assertEquals("3", String.valueOf("abc".length())); }
 @Test void q7(){ assertEquals("bc", String.valueOf("abc".substring(1))); }
 @Test void q8(){ assertEquals("true", String.valueOf("a".equals("a"))); }
 @Test void q9(){ assertEquals("x", String.valueOf("  x ".strip())); }
 @Test void q10(){ assertEquals("false", String.valueOf("abc".contains("d"))); }
 @Test void q11(){ assertEquals("3", String.valueOf(List.of(1,2,3).size())); }
 @Test void q12(){ assertEquals("2", String.valueOf(List.of(1,2,3).get(1))); }
 @Test void q13(){ assertEquals("false", String.valueOf(List.of(1,2).contains(3))); }
 @Test void q14(){ assertEquals("false", String.valueOf(List.of(1,2).isEmpty())); }
 @Test void q15(){ assertEquals("2", String.valueOf(List.of(1,2,3).indexOf(3))); }
 @Test void q16(){ assertEquals("2", String.valueOf(new HashSet<>(List.of(1,1,2)).size())); }
 @Test void q17(){ assertEquals("1", String.valueOf(Map.of("a",1).get("a"))); }
 @Test void q18(){ assertEquals("0", String.valueOf(Map.of("a",1).getOrDefault("b",0))); }
 @Test void q19(){ assertEquals("false", String.valueOf(Map.of("a",1).containsKey("b"))); }
 @Test void q20(){ assertEquals("true", String.valueOf(Set.of(1,2).contains(2))); }
 @Test void q21(){ assertEquals("3", String.valueOf(List.of(1,2,3).stream().count())); }
 @Test void q22(){ assertEquals("2", String.valueOf(List.of(1,2,3).stream().filter(x->x>1).count())); }
 @Test void q23(){ assertEquals("[2, 4]", String.valueOf(List.of(1,2).stream().map(x->x*2).toList())); }
 @Test void q24(){ assertEquals("6", String.valueOf(List.of(1,2,3).stream().reduce(0,Integer::sum))); }
 @Test void q25(){ assertEquals("[1, 2, 3]", String.valueOf(List.of(3,1,2).stream().sorted().toList())); }
 @Test void q26(){ assertEquals("x", String.valueOf(Optional.empty().orElse("x"))); }
 @Test void q27(){ assertEquals("true", String.valueOf(Optional.of("a").isPresent())); }
 @Test void q28(){ assertEquals("12", String.valueOf(Integer.parseInt("12"))); }
 @Test void q29(){assertThrows(NumberFormatException.class,()->Integer.parseInt("x"));}
 @Test void q30(){assertThrows(IndexOutOfBoundsException.class,()->List.of(1).get(2));}
 @Test void q31(){for(int n:new int[]{-2,0,2,3}) assertEquals(n!=3,n%2==0);}
 @Test void q32(){List<Integer> xs=List.of(1,2,3);assertEquals(6,xs.stream().mapToInt(Integer::intValue).sum());}
 @Test void q33(){for(String s:new String[]{null,""," "}) assertTrue(s==null||s.isBlank());}
 @Test void q34(){Map<String,Integer> m=new HashMap<>();m.merge("k",1,Integer::sum);m.merge("k",1,Integer::sum);assertEquals(2,m.get("k"));}
 @Test void q35(){List<String> xs=List.of("a"," ","b");assertEquals(List.of("a","b"),xs.stream().filter(s->!s.isBlank()).toList());}
}
