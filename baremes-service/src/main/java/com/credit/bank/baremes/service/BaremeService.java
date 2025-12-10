package com.credit.bank.baremes.service;

import com.credit.bank.baremes.entity.Bareme;
import com.credit.bank.baremes.dto.BaremeDTO;
import com.credit.bank.baremes.repository.BaremeRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import java.util.List;
import java.util.Optional;

@Service
public class BaremeService {
    
    @Autowired
    private BaremeRepository baremeRepository;
    
    public BaremeDTO selectBareme(Integer duree, Double montant) {
        List<Bareme> applicableBaremes = baremeRepository.findApplicableBaremes(duree, montant);
        
        if (applicableBaremes.isEmpty()) {
            return null;
        }
        
        // Return the first one (with lowest rate due to ORDER BY in query)
        return BaremeDTO.fromEntity(applicableBaremes.get(0));
    }
    
    public BaremeDTO getBareme(String referenceBareme) {
        Bareme bareme = baremeRepository.findByReferenceBareme(referenceBareme);
        if (bareme != null) {
            return BaremeDTO.fromEntity(bareme);
        }
        return null;
    }
    
    public List<BaremeDTO> getAllBaremes() {
        return baremeRepository.findAll().stream()
            .map(BaremeDTO::fromEntity)
            .toList();
    }
    
    public BaremeDTO createBareme(BaremeDTO baremeDTO) {
        Bareme bareme = new Bareme();
        bareme.setReferenceBareme(baremeDTO.getReferenceBareme());
        bareme.setTauxNominal(baremeDTO.getTauxNominal());
        bareme.setDureeMinimale(baremeDTO.getDureeMinimale());
        bareme.setDureeMaximale(baremeDTO.getDureeMaximale());
        bareme.setMontantMinimal(baremeDTO.getMontantMinimal());
        bareme.setMontantMaximal(baremeDTO.getMontantMaximal());
        
        Bareme savedBareme = baremeRepository.save(bareme);
        return BaremeDTO.fromEntity(savedBareme);
    }
}
