package com.credit.bank.blacklist.service;

import com.credit.bank.blacklist.repository.BlacklistRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class BlacklistService {
    
    @Autowired
    private BlacklistRepository blacklistRepository;
    
    public boolean isClientInBlacklist(String cin) {
        return blacklistRepository.findByCin(cin) != null;
    }
}
