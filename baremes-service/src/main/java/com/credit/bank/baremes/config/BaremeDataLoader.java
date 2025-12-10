package com.credit.bank.baremes.config;

import com.credit.bank.baremes.entity.Bareme;
import com.credit.bank.baremes.repository.BaremeRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
public class BaremeDataLoader implements CommandLineRunner {
    
    @Autowired
    private BaremeRepository baremeRepository;
    
    @Override
    public void run(String... args) throws Exception {
        // Check if data already exists
        if (baremeRepository.count() > 0) {
            return;
        }
        
        // Create default baremes
        Bareme bareme1 = new Bareme();
        bareme1.setReferenceBareme("BAR001");
        bareme1.setTauxNominal(5.0);
        bareme1.setDureeMinimale(6);
        bareme1.setDureeMaximale(36);
        bareme1.setMontantMinimal(1000.0);
        bareme1.setMontantMaximal(50000.0);
        baremeRepository.save(bareme1);
        
        Bareme bareme2 = new Bareme();
        bareme2.setReferenceBareme("BAR002");
        bareme2.setTauxNominal(4.5);
        bareme2.setDureeMinimale(37);
        bareme2.setDureeMaximale(60);
        bareme2.setMontantMinimal(10000.0);
        bareme2.setMontantMaximal(100000.0);
        baremeRepository.save(bareme2);
        
        Bareme bareme3 = new Bareme();
        bareme3.setReferenceBareme("BAR003");
        bareme3.setTauxNominal(4.0);
        bareme3.setDureeMinimale(61);
        bareme3.setDureeMaximale(120);
        bareme3.setMontantMinimal(20000.0);
        bareme3.setMontantMaximal(500000.0);
        baremeRepository.save(bareme3);
        
        System.out.println("✅ Default baremes loaded successfully");
    }
}
