package dev.tetsu.taskapi;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import com.fasterxml.jackson.databind.ObjectMapper;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;
@SpringBootTest(properties={"spring.datasource.url=jdbc:h2:mem:referenceauth;DB_CLOSE_DELAY=-1","REFERENCE_ALICE_PASSWORD=alice-test-only","REFERENCE_BOB_PASSWORD=bob-test-only"})
@ActiveProfiles("reference-auth")
@AutoConfigureMockMvc
class ReferenceAuthTest {
 @Autowired MockMvc mvc;
 @Autowired ObjectMapper mapper;
 @Test void ownershipAndDuplicates()throws Exception{
  mvc.perform(get("/tasks")).andExpect(status().isUnauthorized());
  mvc.perform(get("/tasks").with(httpBasic("alice","wrong"))).andExpect(status().isUnauthorized());
  String json="{\"title\":\"private task\"}";
  String body=mvc.perform(post("/tasks").with(httpBasic("alice","alice-test-only")).with(csrf()).contentType("application/json").content(json)).andExpect(status().isCreated()).andReturn().getResponse().getContentAsString();
  long id=mapper.readTree(body).get("id").asLong();
  mvc.perform(get("/tasks/"+id).with(httpBasic("alice","alice-test-only"))).andExpect(status().isOk());
  mvc.perform(get("/tasks/"+id).with(httpBasic("bob","bob-test-only"))).andExpect(status().isNotFound()).andExpect(jsonPath("$.status").value(404));
  mvc.perform(get("/tasks").with(httpBasic("bob","bob-test-only"))).andExpect(jsonPath("$.length()").value(0));
  mvc.perform(delete("/tasks/"+id).with(httpBasic("bob","bob-test-only")).with(csrf())).andExpect(status().isNotFound());
  mvc.perform(patch("/tasks/"+id+"/complete").with(httpBasic("bob","bob-test-only")).with(csrf())).andExpect(status().isNotFound());
  mvc.perform(patch("/tasks/"+id).with(httpBasic("bob","bob-test-only")).with(csrf()).contentType("application/json").content(json)).andExpect(status().isNotFound());
  mvc.perform(post("/tasks").with(httpBasic("alice","alice-test-only")).with(csrf()).contentType("application/json").content(json)).andExpect(status().isConflict()).andExpect(jsonPath("$.status").value(409));
  mvc.perform(post("/tasks").with(httpBasic("bob","bob-test-only")).with(csrf()).contentType("application/json").content(json)).andExpect(status().isCreated());
  mvc.perform(post("/tasks").with(httpBasic("alice","alice-test-only")).contentType("application/json").content(json)).andExpect(status().isForbidden());
 }
}
