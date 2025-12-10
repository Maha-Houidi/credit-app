package com.credit.bank.gateway;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.gateway.route.RouteLocator;
import org.springframework.cloud.gateway.route.builder.RouteLocatorBuilder;
import org.springframework.context.annotation.Bean;

@SpringBootApplication
public class ApiGatewayApplication {
    
    public static void main(String[] args) {
        SpringApplication.run(ApiGatewayApplication.class, args);
    }
    
    @Bean
    public RouteLocator customRoutes(RouteLocatorBuilder builder) {
        return builder.routes()
            .route("client-service", r -> r
                .path("/api/clients/**")
                .uri("http://localhost:8081"))
            .route("baremes-service", r -> r
                .path("/api/baremes/**")
                .uri("http://localhost:8082"))
            .route("credit-service", r -> r
                .path("/api/credits/**")
                .uri("http://localhost:8083"))
            .route("blacklist-service", r -> r
                .path("/api/blacklist/**")
                .uri("http://localhost:8084"))
            .route("scoring-service", r -> r
                .path("/api/scoring/**")
                .uri("http://localhost:8085"))
            .route("decision-service", r -> r
                .path("/api/decisions/**")
                .uri("http://localhost:8086"))
            .build();
    }
}
