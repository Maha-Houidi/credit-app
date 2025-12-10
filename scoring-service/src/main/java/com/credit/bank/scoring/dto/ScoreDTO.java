package com.credit.bank.scoring.dto;

import com.credit.bank.scoring.entity.Score;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDateTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class ScoreDTO {
    private Long id;
    private String referenceDossier;
    private Integer score;
    private String evaluation;
    private LocalDateTime dateCreation;
    
    public static ScoreDTO fromEntity(Score scoreEntity) {
        ScoreDTO dto = new ScoreDTO();
        dto.setId(scoreEntity.getId());
        dto.setReferenceDossier(scoreEntity.getReferenceDossier());
        dto.setScore(scoreEntity.getScore());
        dto.setEvaluation(scoreEntity.getEvaluation().toString());
        dto.setDateCreation(scoreEntity.getDateCreation());
        return dto;
    }
}
