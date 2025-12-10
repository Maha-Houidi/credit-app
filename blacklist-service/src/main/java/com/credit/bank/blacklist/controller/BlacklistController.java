package com.credit.bank.blacklist.controller;

import com.credit.bank.blacklist.service.BlacklistService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/blacklist")
@CrossOrigin(origins = "*")
public class BlacklistController {
    
    @Autowired
    private BlacklistService blacklistService;
    
    @GetMapping("/check/{cin}")
    public ResponseEntity<Map<String, Object>> checkBlacklist(@PathVariable String cin) {
        boolean isBlacklisted = blacklistService.isClientInBlacklist(cin);
        
        Map<String, Object> response = new HashMap<>();
        response.put("cin", cin);
        response.put("isBlacklisted", isBlacklisted);
        
        return ResponseEntity.ok(response);
    }
}
