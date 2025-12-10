package com.credit.bank.client.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDate;

@Entity
@Table(name = "clients")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Client {
    @Id
    private String cin; // Client Identification Number
    
    @Column(nullable = false)
    private String nom;
    
    @Column(nullable = false)
    private String prenom;
    
    @Column(nullable = false)
    private LocalDate dateNaissance;
    
    @Column(nullable = false)
    private Double salaireMensuel;
    
    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private TypeContrat typeContrat;
    
    @Column(nullable = false, updatable = false)
    private LocalDate dateCreation;
    
    @PrePersist
    protected void onCreate() {
        dateCreation = LocalDate.now();
    }
    
    public enum TypeContrat {
        CDI, CDD, CIVP
    }
}
