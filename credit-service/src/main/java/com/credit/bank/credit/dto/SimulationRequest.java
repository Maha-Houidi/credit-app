package com.credit.bank.credit.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class SimulationRequest {
    private String clientCin;
    private String nom;
    private String prenom;
    private Double montantDemande;
    private Integer dureeDemandee;
}
