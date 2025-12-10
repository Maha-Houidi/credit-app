package com.credit.bank.decision.repository;

import com.credit.bank.decision.entity.Decision;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface DecisionRepository extends JpaRepository<Decision, Long> {
    Decision findByReferenceDossier(String referenceDossier);
}
