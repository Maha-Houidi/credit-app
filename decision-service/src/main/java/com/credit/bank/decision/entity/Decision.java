package com.credit.bank.decision.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDate;

@Entity
@Table(name = "decisions")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Decision {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false)
    private String referenceDossier;
    
    @Column(nullable = false)
    private LocalDate dateDecision;
    
    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private StatutDecision statut;
    
    public enum StatutDecision {
        ACCEPTATION, REFUS
    }
}
