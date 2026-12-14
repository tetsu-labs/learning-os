package dev.tetsu.taskapi;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.net.URI;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

record CreateTaskRequest(@NotBlank @Size(max = 200) String title) {}
record ReviseTaskRequest(@NotBlank @Size(max=200) String title, java.time.LocalDate dueDate) {}
record TaskResponse(Long id, String title, boolean completed, java.time.LocalDate dueDate) {
    static TaskResponse from(Task task) {
        return new TaskResponse(task.getId(), task.getTitle(), task.isCompleted(),task.getDueDate());
    }
}

@RestController
@RequestMapping("/tasks")
public class TaskController {
    private final TaskService service;
    public TaskController(TaskService service) { this.service = service; }

    @GetMapping public List<TaskResponse> list(@RequestParam(required=false) Boolean completed,
        @RequestParam(defaultValue="0") int page,@RequestParam(defaultValue="100") int size,
        @RequestParam(defaultValue="id") String sort,@RequestParam(defaultValue="asc") String direction){
        return service.search(completed,page,size,sort,direction);
    }
    @PatchMapping("/{id}") public TaskResponse revise(@PathVariable long id,@Valid @RequestBody ReviseTaskRequest request){
        return service.revise(id,request.title(),request.dueDate());
    }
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
