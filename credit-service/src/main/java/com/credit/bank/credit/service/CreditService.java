package com.credit.bank.credit.service;

import com.credit.bank.credit.entity.DossierCredit;
import com.credit.bank.credit.dto.DossierCreditDTO;
import com.credit.bank.credit.dto.SimulationRequest;
import com.credit.bank.credit.repository.DossierCreditRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import java.util.UUID;
import java.util.logging.Logger;

@Service
public class CreditService {
    
    private static final Logger logger = Logger.getLogger(CreditService.class.getName());
    
    @Autowired
    private DossierCreditRepository dossierRepository;
    
    @Autowired
    private RestTemplate restTemplate;
    
    public DossierCreditDTO createDossierCredit(SimulationRequest request) {
        logger.info("Creating dossier credit for CIN: " + request.getClientCin());
        
        if (request.getMontantDemande() == null || request.getDureeDemandee() == null) {
            throw new IllegalArgumentException("montantDemande and dureeDemandee are required");
        }
        
        // Get applicable bareme from baremes-service
        String baremeUrl = "http://localhost:8082/api/baremes/select?duree=" + 
                          request.getDureeDemandee() + "&montant=" + request.getMontantDemande();
        
        logger.info("Calling bareme service: " + baremeUrl);
        
        BaremeResponse bareme = null;
        try {
            bareme = restTemplate.getForObject(baremeUrl, BaremeResponse.class);
            logger.info("Bareme found: " + bareme.getReferenceBareme() + " rate: " + bareme.getTauxNominal());
        } catch (Exception e) {
            logger.warning("Bareme service failed (" + e.getMessage() + "), using default rate");
            bareme = new BaremeResponse();
            bareme.setReferenceBareme("DEFAULT");
            bareme.setTauxNominal(5.0); // default 5% rate
        }
        
        // Calculate interest and monthly payment
        Double tauxNominal = bareme.getTauxNominal() != null ? bareme.getTauxNominal() : 5.0;
        Double interet = request.getMontantDemande() * (tauxNominal / 100.0);
        Double mensualite = (request.getMontantDemande() + interet) / request.getDureeDemandee();
        
        // Create dossier
        DossierCredit dossier = new DossierCredit();
        dossier.setReferenceDossier("DOSS-" + UUID.randomUUID().toString());
        dossier.setClientCin(request.getClientCin());
        dossier.setMontantCredit(request.getMontantDemande());
        dossier.setReferenceBareme(bareme.getReferenceBareme());
        dossier.setInteret(interet);
        dossier.setDureeCredit(request.getDureeDemandee());
        dossier.setMensualite(mensualite);
        
        DossierCredit savedDossier = dossierRepository.save(dossier);
        logger.info("Dossier created: " + savedDossier.getReferenceDossier());
        return DossierCreditDTO.fromEntity(savedDossier);
    }
    
    public DossierCreditDTO getDossier(String referenceDossier) {
        DossierCredit dossier = dossierRepository.findByReferenceDossier(referenceDossier);
        if (dossier != null) {
            return DossierCreditDTO.fromEntity(dossier);
        }
        return null;
    }
}

// Simple DTO for Bareme response
class BaremeResponse {
    private String referenceBareme;
    private Double tauxNominal;
    
    public String getReferenceBareme() { return referenceBareme; }
    public void setReferenceBareme(String referenceBareme) { this.referenceBareme = referenceBareme; }
    
    public Double getTauxNominal() { return tauxNominal; }
    public void setTauxNominal(Double tauxNominal) { this.tauxNominal = tauxNominal; }
}

