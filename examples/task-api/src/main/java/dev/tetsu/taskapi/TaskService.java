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
        return repository.findAllByOwner(owner()).stream().map(TaskResponse::from).toList();
    }

    @Transactional(readOnly = true)
    public TaskResponse get(long id) { return TaskResponse.from(find(id)); }

    @Transactional
    public TaskResponse create(String title) {
        return TaskResponse.from(persist(new Task(title,owner())));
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

    @Transactional
    public TaskResponse revise(long id,String title,java.time.LocalDate dueDate){
        Task t=find(id);t.revise(title,dueDate);return TaskResponse.from(persist(t));
    }
    @Transactional(readOnly=true)
    public List<TaskResponse> search(Boolean completed,int page,int size,String sort,String direction){
        if(page<0||size<1||size>100||!List.of("id","title").contains(sort)||!List.of("asc","desc").contains(direction))
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid paging or sort");
        var order=org.springframework.data.domain.Sort.by(org.springframework.data.domain.Sort.Direction.fromString(direction),sort);
        if(!sort.equals("id"))order=order.and(org.springframework.data.domain.Sort.by("id"));
        var request=org.springframework.data.domain.PageRequest.of(page,size,order);
        return (completed==null?repository.findByOwner(owner(),request):repository.findByOwnerAndCompleted(owner(),completed,request)).map(TaskResponse::from).getContent();
    }
    private String owner(){
        var a=org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
        if(a==null||a instanceof org.springframework.security.authentication.AnonymousAuthenticationToken) return "legacy";
        return a.getName();
    }
    private Task persist(Task t){
        try{return repository.saveAndFlush(t);}
        catch(org.springframework.dao.DataIntegrityViolationException e){
            Throwable cause=e;
            while(cause!=null){
                if(cause instanceof java.sql.SQLException sql &&
                    ("23505".equals(sql.getSQLState())||sql.getErrorCode()==1062))
                    throw new ResponseStatusException(HttpStatus.CONFLICT,"Duplicate title");
                cause=cause.getCause();
            }
            throw e;
        }
    }
    private Task find(long id) {
        return repository.findByIdAndOwner(id,owner())
          .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Task not found"));
    }
}
