package dev.tetsu.taskapi;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;
import com.fasterxml.jackson.databind.ObjectMapper;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;
@SpringBootTest(properties="spring.datasource.url=jdbc:h2:mem:curriculumhttp;DB_CLOSE_DELAY=-1")
@AutoConfigureMockMvc
class CurriculumHttpTest {
 @Autowired MockMvc mvc;
 @Autowired ObjectMapper mapper;
 @Test void q41() throws Exception {mvc.perform(post("/tasks").contentType("application/json").content("{\"title\":\"Q41\"}")).andExpect(status().isCreated());}
 @Test void q42() throws Exception {mvc.perform(get("/tasks/999999999")).andExpect(status().isNotFound());}
 @Test void q43() throws Exception {mvc.perform(post("/tasks").contentType("application/json").content("{\"title\":\" \"}")).andExpect(status().isBadRequest());}
 @Test void q44() throws Exception {
 String body=mvc.perform(post("/tasks").contentType("application/json").content("{\"title\":\"Q44\"}")).andExpect(status().isCreated()).andReturn().getResponse().getContentAsString();
 long id=mapper.readTree(body).get("id").asLong();
 mvc.perform(delete("/tasks/"+id)).andExpect(status().isNoContent());
 }
 @Test void q45() throws Exception {mvc.perform(get("/actuator/health")).andExpect(status().isOk()).andExpect(jsonPath("$.status").value("UP"));}
}
