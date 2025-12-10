package com.credit.bank.credit.repository;

import com.credit.bank.credit.entity.DossierCredit;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface DossierCreditRepository extends JpaRepository<DossierCredit, Long> {
    DossierCredit findByReferenceDossier(String referenceDossier);
}
