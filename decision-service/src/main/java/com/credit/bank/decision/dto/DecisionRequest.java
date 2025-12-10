package com.credit.bank.decision.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class DecisionRequest {
    private String referenceDossier;
    private String scoreEvaluation; // ROUGE or VERT
}
