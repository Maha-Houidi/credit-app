package com.credit.bank.scoring.controller;

import com.credit.bank.scoring.dto.ScoringRequest;
import com.credit.bank.scoring.dto.ScoreDTO;
import com.credit.bank.scoring.service.ScoringService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/scoring")
@CrossOrigin(origins = "*")
public class ScoringController {
    
    @Autowired
    private ScoringService scoringService;
    
    @PostMapping("/calculate")
    public ResponseEntity<ScoreDTO> calculateScore(@RequestBody ScoringRequest request) {
        try {
            ScoreDTO score = scoringService.calculateScore(request);
            return ResponseEntity.ok(score);
        } catch (Exception e) {
            return ResponseEntity.badRequest().build();
        }
    }
    
    @GetMapping("/{referenceDossier}")
    public ResponseEntity<ScoreDTO> getScore(@PathVariable String referenceDossier) {
        ScoreDTO score = scoringService.getScore(referenceDossier);
        if (score != null) {
            return ResponseEntity.ok(score);
        }
        return ResponseEntity.notFound().build();
    }
}
