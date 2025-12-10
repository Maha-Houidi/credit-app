package com.credit.bank.blacklist.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDate;

@Entity
@Table(name = "blacklist_bct")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class BlacklistBCT {
    @Id
    private String cin;
    
    @Column(nullable = false)
    private String nom;
    
    @Column(nullable = false)
    private String prenom;
    
    @Column(nullable = false)
    private LocalDate dateAjout;
    
    @Column
    private String raison;
}
