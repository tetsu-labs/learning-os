package dev.tetsu.taskapi;
import org.springframework.context.annotation.*;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.web.SecurityFilterChain;
@Configuration
@Profile("!reference-auth")
class ReferenceLabSecurity {
 // Legacy exercises only; do not expose this profile to an untrusted network.
 @Bean SecurityFilterChain labChain(HttpSecurity http)throws Exception{
  return http.authorizeHttpRequests(a->a.anyRequest().permitAll()).csrf(c->c.disable()).build();
 }
}
