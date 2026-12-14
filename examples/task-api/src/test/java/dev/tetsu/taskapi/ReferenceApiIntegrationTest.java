package dev.tetsu.taskapi;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;
import com.fasterxml.jackson.databind.ObjectMapper;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;
@SpringBootTest(properties="spring.datasource.url=jdbc:h2:mem:referenceapi;DB_CLOSE_DELAY=-1")
@AutoConfigureMockMvc
@Transactional
class ReferenceApiIntegrationTest {
 @Autowired MockMvc mvc;
 @Autowired ObjectMapper mapper;
 long add(String title)throws Exception{
   return mapper.readTree(mvc.perform(post("/tasks").contentType("application/json").content(mapper.writeValueAsString(java.util.Map.of("title",title)))).andExpect(status().isCreated()).andReturn().getResponse().getContentAsString()).get("id").asLong();
 }
 @Test void reviseAndDate()throws Exception{
   long id=add("old");
   mvc.perform(patch("/tasks/"+id).contentType("application/json").content("{\"title\":\"new\",\"dueDate\":\"2027-01-01\"}")).andExpect(status().isOk()).andExpect(jsonPath("$.title").value("new")).andExpect(jsonPath("$.dueDate").value("2027-01-01"));
   mvc.perform(get("/tasks/"+id)).andExpect(jsonPath("$.dueDate").value("2027-01-01"));
   mvc.perform(patch("/tasks/"+id).contentType("application/json").content("{\"title\":\" \"}")).andExpect(status().isBadRequest());
   mvc.perform(patch("/tasks/"+id).contentType("application/json").content("{\"title\":\"new\",\"dueDate\":\"invalid\"}")).andExpect(status().isBadRequest());
   mvc.perform(patch("/tasks/999999999").contentType("application/json").content("{\"title\":\"new\"}")).andExpect(status().isNotFound());
 }
 @Test void filterSortPage()throws Exception{
   add("z");long id=add("a");
   mvc.perform(get("/tasks?completed=false&sort=title&size=1")).andExpect(status().isOk()).andExpect(jsonPath("$[0].id").value(id)).andExpect(jsonPath("$.length()").value(1));
   mvc.perform(patch("/tasks/"+id+"/complete")).andExpect(status().isOk());
   mvc.perform(get("/tasks?completed=true")).andExpect(jsonPath("$[0].id").value(id));
   mvc.perform(get("/tasks?size=101")).andExpect(status().isBadRequest());
   mvc.perform(get("/tasks?sort=bad")).andExpect(status().isBadRequest());
 }
}
