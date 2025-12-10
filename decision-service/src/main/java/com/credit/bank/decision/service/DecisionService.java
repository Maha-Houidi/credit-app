package com.credit.bank.decision.service;

import com.credit.bank.decision.entity.Decision;
import com.credit.bank.decision.dto.DecisionDTO;
import com.credit.bank.decision.dto.DecisionRequest;
import com.credit.bank.decision.repository.DecisionRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import java.time.LocalDate;

@Service
public class DecisionService {
    
    @Autowired
    private DecisionRepository decisionRepository;
    
    public DecisionDTO makeDecision(DecisionRequest request) {
        // Determine decision based on score evaluation
        Decision.StatutDecision statut;
        
        if ("ROUGE".equals(request.getScoreEvaluation())) {
            statut = Decision.StatutDecision.REFUS;
        } else {
            statut = Decision.StatutDecision.ACCEPTATION;
        }
        
        // Create decision
        Decision decision = new Decision();
        decision.setReferenceDossier(request.getReferenceDossier());
        decision.setDateDecision(LocalDate.now());
        decision.setStatut(statut);
        
        Decision savedDecision = decisionRepository.save(decision);
        return DecisionDTO.fromEntity(savedDecision);
    }
    
    public DecisionDTO getDecision(String referenceDossier) {
        Decision decision = decisionRepository.findByReferenceDossier(referenceDossier);
        if (decision != null) {
            return DecisionDTO.fromEntity(decision);
        }
        return null;
    }
}
