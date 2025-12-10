package com.credit.bank.decision.dto;

import com.credit.bank.decision.entity.Decision;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDate;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class DecisionDTO {
    private Long id;
    private String referenceDossier;
    private LocalDate dateDecision;
    private String statut;
    
    public static DecisionDTO fromEntity(Decision decision) {
        DecisionDTO dto = new DecisionDTO();
        dto.setId(decision.getId());
        dto.setReferenceDossier(decision.getReferenceDossier());
        dto.setDateDecision(decision.getDateDecision());
        dto.setStatut(decision.getStatut().toString());
        return dto;
    }
}
