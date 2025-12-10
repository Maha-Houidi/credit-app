package com.credit.bank.client.dto;

import com.credit.bank.client.entity.Client;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDate;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class ClientDTO {
    private String cin;
    private String nom;
    private String prenom;
    private LocalDate dateNaissance;
    private Double salaireMensuel;
    private String typeContrat;
    private LocalDate dateCreation;
    
    public static ClientDTO fromEntity(Client client) {
        ClientDTO dto = new ClientDTO();
        dto.setCin(client.getCin());
        dto.setNom(client.getNom());
        dto.setPrenom(client.getPrenom());
        dto.setDateNaissance(client.getDateNaissance());
        dto.setSalaireMensuel(client.getSalaireMensuel());
        dto.setTypeContrat(client.getTypeContrat().toString());
        dto.setDateCreation(client.getDateCreation());
        return dto;
    }
}
