package dev.tetsu.taskapi;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.net.URI;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

record CreateTaskRequest(@NotBlank @Size(max = 200) String title) {}
record TaskResponse(Long id, String title, boolean completed) {
    static TaskResponse from(Task task) {
        return new TaskResponse(task.getId(), task.getTitle(), task.isCompleted());
    }
}

@RestController
@RequestMapping("/tasks")
public class TaskController {
    private final TaskService service;
    public TaskController(TaskService service) { this.service = service; }

    @GetMapping public List<TaskResponse> list() { return service.list(); }
    @GetMapping("/{id}") public TaskResponse get(@PathVariable long id) { return service.get(id); }

    @PostMapping
    public ResponseEntity<TaskResponse> create(@Valid @RequestBody CreateTaskRequest request) {
        TaskResponse task = service.create(request.title());
        return ResponseEntity.created(URI.create("/tasks/" + task.id())).body(task);
    }

    @PatchMapping("/{id}/complete")
    public TaskResponse complete(@PathVariable long id) { return service.complete(id); }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable long id) {
        service.delete(id);
        return ResponseEntity.noContent().build();
    }
}
