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
    public void revise(String title, java.time.LocalDate dueDate){this.title=title;this.titleKey=key(title);this.dueDate=dueDate;}
    @Column(name="owner_id",nullable=false,length=64)
    private String owner;
    @Column(name="title_key",nullable=false,length=64)
    private String titleKey;
    public String getOwner(){return owner;}
    private static String key(String title){
        try{return java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(title.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
        catch(java.security.NoSuchAlgorithmException e){throw new IllegalStateException(e);}
    }
    protected Task() {}
    public Task(String title) { this(title,"legacy"); }
    public Task(String title,String owner){this.title=title;this.owner=owner;this.titleKey=key(title);}
    public Long getId() { return id; }
    public String getTitle() { return title; }
    public boolean isCompleted() { return completed; }
    public void complete() { completed = true; }
}
