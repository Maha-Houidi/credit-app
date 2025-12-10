package com.credit.bank.credit.controller;

import com.credit.bank.credit.dto.DossierCreditDTO;
import com.credit.bank.credit.dto.SimulationRequest;
import com.credit.bank.credit.service.CreditService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/credits")
@CrossOrigin(origins = "*")
public class CreditController {
    
    @Autowired
    private CreditService creditService;
    
    @PostMapping("/simulate")
    public ResponseEntity<?> simulateCredit(@RequestBody SimulationRequest request) {
        try {
            DossierCreditDTO dossier = creditService.createDossierCredit(request);
            return ResponseEntity.ok(dossier);
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.badRequest().body(new ErrorResponse("Simulation failed: " + e.getMessage()));
        }
    }
    
    public static class ErrorResponse {
        public String message;
        public ErrorResponse(String message) { this.message = message; }
        public String getMessage() { return message; }
    }
    
    @GetMapping("/{referenceDossier}")
    public ResponseEntity<DossierCreditDTO> getDossier(@PathVariable String referenceDossier) {
        DossierCreditDTO dossier = creditService.getDossier(referenceDossier);
        if (dossier != null) {
            return ResponseEntity.ok(dossier);
        }
        return ResponseEntity.notFound().build();
    }
}
