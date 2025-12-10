package com.credit.bank.blacklist.repository;

import com.credit.bank.blacklist.entity.BlacklistBCT;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface BlacklistRepository extends JpaRepository<BlacklistBCT, String> {
    BlacklistBCT findByCin(String cin);
}
