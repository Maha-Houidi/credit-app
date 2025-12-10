package com.credit.bank.credit.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDateTime;

@Entity
@Table(name = "dossiers_credit")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class DossierCredit {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false, unique = true)
    private String referenceDossier;
    
    @Column(nullable = false)
    private String clientCin;
    
    @Column(nullable = false)
    private Double montantCredit;
    
    @Column(nullable = false)
    private String referenceBareme;
    
    @Column(nullable = false)
    private Double interet;
    
    @Column(nullable = false)
    private Integer dureeCredit; // in months
    
    @Column(nullable = false)
    private Double mensualite;
    
    @Column(nullable = false, updatable = false)
    private LocalDateTime dateCreation;
    
    @PrePersist
    protected void onCreate() {
        dateCreation = LocalDateTime.now();
    }
}
