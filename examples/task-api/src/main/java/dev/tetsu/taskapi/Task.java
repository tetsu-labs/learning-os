package dev.tetsu.taskapi;

import jakarta.persistence.*;

@Entity
@Table(name = "tasks")
public class Task {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, length = 200)
    private String title;
    @Column(nullable = false)
    private boolean completed;

    @Column(name="due_date")
    private java.time.LocalDate dueDate;
    public java.time.LocalDate getDueDate(){return dueDate;}
    public void revise(String title, java.time.LocalDate dueDate){this.title=title;this.dueDate=dueDate;}
    protected Task() {}
    public Task(String title) { this.title = title; }
    public Long getId() { return id; }
    public String getTitle() { return title; }
    public boolean isCompleted() { return completed; }
    public void complete() { completed = true; }
}
