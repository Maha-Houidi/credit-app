package com.credit.bank.credit.dto;

import com.credit.bank.credit.entity.DossierCredit;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDateTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class DossierCreditDTO {
    private Long id;
    private String referenceDossier;
    private String clientCin;
    private Double montantCredit;
    private String referenceBareme;
    private Double interet;
    private Integer dureeCredit;
    private Double mensualite;
    private LocalDateTime dateCreation;
    
    public static DossierCreditDTO fromEntity(DossierCredit dossier) {
        DossierCreditDTO dto = new DossierCreditDTO();
        dto.setId(dossier.getId());
        dto.setReferenceDossier(dossier.getReferenceDossier());
        dto.setClientCin(dossier.getClientCin());
        dto.setMontantCredit(dossier.getMontantCredit());
        dto.setReferenceBareme(dossier.getReferenceBareme());
        dto.setInteret(dossier.getInteret());
        dto.setDureeCredit(dossier.getDureeCredit());
        dto.setMensualite(dossier.getMensualite());
        dto.setDateCreation(dossier.getDateCreation());
        return dto;
    }
}
