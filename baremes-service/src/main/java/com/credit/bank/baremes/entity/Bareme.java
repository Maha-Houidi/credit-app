package com.credit.bank.baremes.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "baremes")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Bareme {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false, unique = true)
    private String referenceBareme;
    
    @Column(nullable = false)
    private Double tauxNominal;
    
    @Column(nullable = false)
    private Integer dureeMinimale;
    
    @Column(nullable = false)
    private Integer dureeMaximale;
    
    @Column(nullable = false)
    private Double montantMinimal;
    
    @Column(nullable = false)
    private Double montantMaximal;
}
