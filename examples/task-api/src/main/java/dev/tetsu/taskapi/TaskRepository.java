package dev.tetsu.taskapi;

import org.springframework.data.jpa.repository.JpaRepository;

public interface TaskRepository extends JpaRepository<Task, Long> {
 java.util.Optional<Task> findByIdAndOwner(long id,String owner);
 java.util.List<Task> findAllByOwner(String owner);
 org.springframework.data.domain.Page<Task> findByOwner(String owner,org.springframework.data.domain.Pageable pageable);
 org.springframework.data.domain.Page<Task> findByOwnerAndCompleted(String owner,boolean completed,org.springframework.data.domain.Pageable pageable);
}
