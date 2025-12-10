package com.credit.bank.baremes.repository;

import com.credit.bank.baremes.entity.Bareme;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;
import java.util.List;

@Repository
public interface BaremeRepository extends JpaRepository<Bareme, Long> {
    
    @Query("SELECT b FROM Bareme b WHERE " +
           "b.dureeMinimale <= :duree AND b.dureeMaximale >= :duree AND " +
           "b.montantMinimal <= :montant AND b.montantMaximal >= :montant " +
           "ORDER BY b.tauxNominal ASC")
    List<Bareme> findApplicableBaremes(@Param("duree") Integer duree, 
                                        @Param("montant") Double montant);
    
    Bareme findByReferenceBareme(String referenceBareme);
}
