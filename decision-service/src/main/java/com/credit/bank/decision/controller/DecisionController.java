package com.credit.bank.decision.controller;

import com.credit.bank.decision.dto.DecisionDTO;
import com.credit.bank.decision.dto.DecisionRequest;
import com.credit.bank.decision.service.DecisionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/decisions")
@CrossOrigin(origins = "*")
public class DecisionController {
    
    @Autowired
    private DecisionService decisionService;
    
    @PostMapping
    public ResponseEntity<DecisionDTO> makeDecision(@RequestBody DecisionRequest request) {
        try {
            DecisionDTO decision = decisionService.makeDecision(request);
            return ResponseEntity.ok(decision);
        } catch (Exception e) {
            return ResponseEntity.badRequest().build();
        }
    }
    
    @GetMapping("/{referenceDossier}")
    public ResponseEntity<DecisionDTO> getDecision(@PathVariable String referenceDossier) {
        DecisionDTO decision = decisionService.getDecision(referenceDossier);
        if (decision != null) {
            return ResponseEntity.ok(decision);
        }
        return ResponseEntity.notFound().build();
    }
}
