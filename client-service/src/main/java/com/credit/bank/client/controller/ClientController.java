package com.credit.bank.client.controller;

import com.credit.bank.client.dto.ClientDTO;
import com.credit.bank.client.service.ClientService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/clients")
@CrossOrigin(origins = "*")
public class ClientController {
    
    @Autowired
    private ClientService clientService;
    
    @PostMapping("/get-or-create")
    public ResponseEntity<ClientDTO> getOrCreateClient(@RequestBody ClientDTO clientDTO) {
        ClientDTO result = clientService.getOrCreateClient(clientDTO);
        return ResponseEntity.ok(result);
    }
    
    @GetMapping("/{cin}")
    public ResponseEntity<ClientDTO> getClient(@PathVariable String cin) {
        ClientDTO client = clientService.getClient(cin);
        if (client != null) {
            return ResponseEntity.ok(client);
        }
        return ResponseEntity.notFound().build();
    }
    
    @PutMapping("/{cin}")
    public ResponseEntity<ClientDTO> updateClient(@PathVariable String cin, @RequestBody ClientDTO clientDTO) {
        clientDTO.setCin(cin);
        ClientDTO result = clientService.updateClient(clientDTO);
        if (result != null) {
            return ResponseEntity.ok(result);
        }
        return ResponseEntity.notFound().build();
    }
}
