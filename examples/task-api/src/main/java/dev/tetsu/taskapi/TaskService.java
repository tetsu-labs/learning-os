package dev.tetsu.taskapi;

import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.http.HttpStatus;

@Service
public class TaskService {
    private final TaskRepository repository;
    public TaskService(TaskRepository repository) { this.repository = repository; }

    @Transactional(readOnly = true)
    public List<TaskResponse> list() {
        return repository.findAll().stream().map(TaskResponse::from).toList();
    }

    @Transactional(readOnly = true)
    public TaskResponse get(long id) { return TaskResponse.from(find(id)); }

    @Transactional
    public TaskResponse create(String title) {
        return TaskResponse.from(repository.save(new Task(title)));
    }

    @Transactional
    public TaskResponse complete(long id) {
        Task task = find(id);
        task.complete();
        return TaskResponse.from(task);
    }

    @Transactional
    public void delete(long id) {
        Task task = find(id);
        repository.delete(task);
    }

    private Task find(long id) {
        return repository.findById(id)
          .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Task not found"));
    }
}
