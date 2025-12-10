package com.credit.bank.baremes.dto;

import com.credit.bank.baremes.entity.Bareme;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class BaremeDTO {
    private Long id;
    private String referenceBareme;
    private Double tauxNominal;
    private Integer dureeMinimale;
    private Integer dureeMaximale;
    private Double montantMinimal;
    private Double montantMaximal;
    
    public static BaremeDTO fromEntity(Bareme bareme) {
        BaremeDTO dto = new BaremeDTO();
        dto.setId(bareme.getId());
        dto.setReferenceBareme(bareme.getReferenceBareme());
        dto.setTauxNominal(bareme.getTauxNominal());
        dto.setDureeMinimale(bareme.getDureeMinimale());
        dto.setDureeMaximale(bareme.getDureeMaximale());
        dto.setMontantMinimal(bareme.getMontantMinimal());
        dto.setMontantMaximal(bareme.getMontantMaximal());
        return dto;
    }
}
