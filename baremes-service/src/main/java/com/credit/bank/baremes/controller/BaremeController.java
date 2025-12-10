package com.credit.bank.baremes.controller;

import com.credit.bank.baremes.dto.BaremeDTO;
import com.credit.bank.baremes.service.BaremeService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.List;

@RestController
@RequestMapping("/api/baremes")
@CrossOrigin(origins = "*")
public class BaremeController {
    
    @Autowired
    private BaremeService baremeService;
    
    @GetMapping("/select")
    public ResponseEntity<BaremeDTO> selectBareme(
            @RequestParam Integer duree,
            @RequestParam Double montant) {
        BaremeDTO bareme = baremeService.selectBareme(duree, montant);
        if (bareme != null) {
            return ResponseEntity.ok(bareme);
        }
        return ResponseEntity.notFound().build();
    }
    
    @GetMapping("/{reference}")
    public ResponseEntity<BaremeDTO> getBareme(@PathVariable String reference) {
        BaremeDTO bareme = baremeService.getBareme(reference);
        if (bareme != null) {
            return ResponseEntity.ok(bareme);
        }
        return ResponseEntity.notFound().build();
    }
    
    @GetMapping
    public ResponseEntity<List<BaremeDTO>> getAllBaremes() {
        return ResponseEntity.ok(baremeService.getAllBaremes());
    }
    
    @PostMapping
    public ResponseEntity<BaremeDTO> createBareme(@RequestBody BaremeDTO baremeDTO) {
        BaremeDTO created = baremeService.createBareme(baremeDTO);
        return ResponseEntity.ok(created);
    }
}
