package com.credit.bank.client.service;

import com.credit.bank.client.entity.Client;
import com.credit.bank.client.dto.ClientDTO;
import com.credit.bank.client.repository.ClientRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import java.util.Optional;

@Service
public class ClientService {
    
    @Autowired
    private ClientRepository clientRepository;
    
    public ClientDTO getOrCreateClient(ClientDTO clientDTO) {
        Optional<Client> existingClient = Optional.ofNullable(
            clientRepository.findByCin(clientDTO.getCin())
        );
        
        if (existingClient.isPresent()) {
            return ClientDTO.fromEntity(existingClient.get());
        }
        
        // Create new client
        Client newClient = new Client();
        newClient.setCin(clientDTO.getCin());
        newClient.setNom(clientDTO.getNom());
        newClient.setPrenom(clientDTO.getPrenom());
        newClient.setDateNaissance(clientDTO.getDateNaissance());
        newClient.setSalaireMensuel(clientDTO.getSalaireMensuel());
        newClient.setTypeContrat(Client.TypeContrat.valueOf(clientDTO.getTypeContrat()));
        
        Client savedClient = clientRepository.save(newClient);
        return ClientDTO.fromEntity(savedClient);
    }
    
    public ClientDTO getClient(String cin) {
        Client client = clientRepository.findByCin(cin);
        if (client != null) {
            return ClientDTO.fromEntity(client);
        }
        return null;
    }
    
    public ClientDTO updateClient(ClientDTO clientDTO) {
        Client client = clientRepository.findByCin(clientDTO.getCin());
        if (client != null) {
            client.setNom(clientDTO.getNom());
            client.setPrenom(clientDTO.getPrenom());
            client.setDateNaissance(clientDTO.getDateNaissance());
            client.setSalaireMensuel(clientDTO.getSalaireMensuel());
            client.setTypeContrat(Client.TypeContrat.valueOf(clientDTO.getTypeContrat()));
            Client updatedClient = clientRepository.save(client);
            return ClientDTO.fromEntity(updatedClient);
        }
        return null;
    }
}
