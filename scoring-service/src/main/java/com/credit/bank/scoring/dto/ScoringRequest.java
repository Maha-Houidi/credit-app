package com.credit.bank.scoring.dto;

import com.credit.bank.scoring.entity.Score;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDateTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class ScoringRequest {
    private String referenceDossier;
    private String clientCin;
    private Double salaire;
    private String typeContrat;
    private Double mensualite;
}
