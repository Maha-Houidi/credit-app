package com.credit.bank.scoring.repository;

import com.credit.bank.scoring.entity.Score;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface ScoreRepository extends JpaRepository<Score, Long> {
    Score findByReferenceDossier(String referenceDossier);
}
