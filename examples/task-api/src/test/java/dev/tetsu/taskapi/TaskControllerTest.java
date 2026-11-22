package dev.tetsu.taskapi;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest(properties = "spring.datasource.url=jdbc:h2:mem:testdb;DB_CLOSE_DELAY=-1")
@AutoConfigureMockMvc
@Transactional
class TaskControllerTest {
    @Autowired MockMvc mvc;

    @Test void createsAndLists() throws Exception {
        mvc.perform(post("/tasks").contentType(MediaType.APPLICATION_JSON)
               .content("{\"title\":\"Study Java\"}"))
           .andExpect(status().isCreated())
           .andExpect(jsonPath("$.title").value("Study Java"))
           .andExpect(jsonPath("$.completed").value(false));

        mvc.perform(get("/tasks")).andExpect(status().isOk())
           .andExpect(jsonPath("$[0].title").value("Study Java"));
    }

    @Test void rejectsBlankTitle() throws Exception {
        mvc.perform(post("/tasks").contentType(MediaType.APPLICATION_JSON)
                .content("{\"title\":\"   \"}"))
           .andExpect(status().isBadRequest());
    }

    @Test void unknownIdReturns404() throws Exception {
        mvc.perform(get("/tasks/999999")).andExpect(status().isNotFound());
        mvc.perform(delete("/tasks/999999")).andExpect(status().isNotFound());
    }

    @Test void completionAndDeletion() throws Exception {
        String location = mvc.perform(post("/tasks").contentType(MediaType.APPLICATION_JSON)
                .content("{\"title\":\"Finish test\"}"))
            .andExpect(status().isCreated())
            .andReturn().getResponse().getHeader("Location");
        mvc.perform(patch(location + "/complete")).andExpect(status().isOk())
           .andExpect(jsonPath("$.completed").value(true));
        mvc.perform(delete(location)).andExpect(status().isNoContent());
        mvc.perform(get(location)).andExpect(status().isNotFound());
    }
}
