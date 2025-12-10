package com.credit.bank.scoring.service;

import com.credit.bank.scoring.entity.Score;
import com.credit.bank.scoring.dto.ScoringRequest;
import com.credit.bank.scoring.dto.ScoreDTO;
import com.credit.bank.scoring.repository.ScoreRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import java.util.HashMap;
import java.util.Map;

@Service
public class ScoringService {
    
    @Autowired
    private ScoreRepository scoreRepository;
    
    @Autowired
    private RestTemplate restTemplate;
    
    public ScoreDTO calculateScore(ScoringRequest request) {
        // Check required fields
        if (request.getClientCin() == null || request.getReferenceDossier() == null) {
            throw new IllegalArgumentException("clientCin and referenceDossier are required");
        }
        
        // Initialize score
        int calculatedScore = 0;
        
        System.out.println("=== SCORING CALCULATION ===");
        System.out.println("CIN: " + request.getClientCin());
        System.out.println("Salaire: " + request.getSalaire());
        System.out.println("Type Contrat: " + request.getTypeContrat());
        System.out.println("Mensualite: " + request.getMensualite());
        
        // Check blacklist
        String blacklistUrl = "http://localhost:8084/api/blacklist/check/" + request.getClientCin();
        
        try {
            BlacklistResponse blacklistResponse = restTemplate.getForObject(blacklistUrl, BlacklistResponse.class);
            
            if (blacklistResponse != null && blacklistResponse.isBlacklisted()) {
                System.out.println("❌ Client is BLACKLISTED - Score = 0");
                Score score = new Score();
                score.setReferenceDossier(request.getReferenceDossier());
                score.setScore(0);
                score.setEvaluation(Score.EvaluationScore.ROUGE);
                
                Score savedScore = scoreRepository.save(score);
                return ScoreDTO.fromEntity(savedScore);
            }
            
            System.out.println("✅ Client NOT blacklisted");
            
            // === SCORING ALGORITHM ===
            // Start with 0 points
            calculatedScore = 0;
            System.out.println("\n📊 Applying scoring rules:");
            
            // Rule 1: Si salaire > 2000 → Score = score + 20
            if (request.getSalaire() != null && request.getSalaire() > 2000) {
                calculatedScore += 20;
                System.out.println("✓ Salaire > 2000: +20 points (current: " + calculatedScore + ")");
            } 
            // Rule 2: Si Salaire > 1000 et salaire < 2000 → Score = score + 10
            else if (request.getSalaire() != null && request.getSalaire() > 1000 && request.getSalaire() <= 2000) {
                calculatedScore += 10;
                System.out.println("✓ 1000 < Salaire <= 2000: +10 points (current: " + calculatedScore + ")");
            }
            else if (request.getSalaire() != null) {
                System.out.println("✗ Salaire <= 1000: +0 points (current: " + calculatedScore + ")");
            }
            
            // Rule 3: Si type contrat = CDI → Score = score + 30
            if ("CDI".equalsIgnoreCase(request.getTypeContrat())) {
                calculatedScore += 30;
                System.out.println("✓ Type Contrat = CDI: +30 points (current: " + calculatedScore + ")");
            }
            else if ("CDD".equalsIgnoreCase(request.getTypeContrat())) {
                System.out.println("✗ Type Contrat = CDD: +0 points (current: " + calculatedScore + ")");
            }
            else {
                System.out.println("⚠ Type Contrat unknown: +0 points (current: " + calculatedScore + ")");
            }
            
            // Rule 4: Si Mensualité / salaire < 0.45 → Score = score + 50
            if (request.getMensualite() != null && request.getSalaire() != null && request.getSalaire() > 0) {
                Double ratio = request.getMensualite() / request.getSalaire();
                if (ratio < 0.45) {
                    calculatedScore += 50;
                    System.out.println("✓ Mensualite/Salaire (" + String.format("%.2f", ratio) + ") < 0.45: +50 points (current: " + calculatedScore + ")");
                }
                else {
                    System.out.println("✗ Mensualite/Salaire (" + String.format("%.2f", ratio) + ") >= 0.45: +0 points (current: " + calculatedScore + ")");
                }
            }
            else {
                System.out.println("⚠ Cannot calculate mensualite/salaire ratio: +0 points");
            }
            
            // Determine evaluation based on score
            Score.EvaluationScore evaluation;
            if (calculatedScore < 50) {
                evaluation = Score.EvaluationScore.ROUGE;
            }
            else if (calculatedScore < 80) {
                evaluation = Score.EvaluationScore.VERT;
            }
            else {
                evaluation = Score.EvaluationScore.VERT;
            }
            
            System.out.println("\n🎯 FINAL SCORE: " + calculatedScore + " - Evaluation: " + evaluation);
            
            // Save score
            Score score = new Score();
            score.setReferenceDossier(request.getReferenceDossier());
            score.setScore(calculatedScore);
            score.setEvaluation(evaluation);
            
            Score savedScore = scoreRepository.save(score);
            return ScoreDTO.fromEntity(savedScore);
            
        } catch (Exception e) {
            System.out.println("❌ Error calculating score: " + e.getMessage());
            e.printStackTrace();
            throw new RuntimeException("Error calculating score: " + e.getMessage());
        }
    }
    
    public ScoreDTO getScore(String referenceDossier) {
        Score score = scoreRepository.findByReferenceDossier(referenceDossier);
        if (score != null) {
            return ScoreDTO.fromEntity(score);
        }
        return null;
    }
}

// Simple DTO for blacklist response
class BlacklistResponse {
    private String cin;
    private boolean isBlacklisted;
    
    public String getCin() { return cin; }
    public void setCin(String cin) { this.cin = cin; }
    
    public boolean isBlacklisted() { return isBlacklisted; }
    public void setBlacklisted(boolean blacklisted) { isBlacklisted = blacklisted; }
}
