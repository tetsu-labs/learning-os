package dev.tetsu.taskapi;
import org.springframework.context.annotation.*;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.core.userdetails.*;
import org.springframework.security.provisioning.InMemoryUserDetailsManager;
import org.springframework.beans.factory.annotation.Value;
@Configuration
@Profile("reference-auth")
class ReferenceSecurity {
 @Bean SecurityFilterChain referenceChain(HttpSecurity http) throws Exception {
  return http.authorizeHttpRequests(a->a.requestMatchers("/actuator/health").permitAll().anyRequest().authenticated())
   .httpBasic(org.springframework.security.config.Customizer.withDefaults())
   .sessionManagement(s->s.sessionCreationPolicy(SessionCreationPolicy.STATELESS)).build();
 }
 @Bean UserDetailsService referenceUsers(@Value("${REFERENCE_ALICE_PASSWORD}") String alice,@Value("${REFERENCE_BOB_PASSWORD}") String bob){
  if(alice.isBlank()||bob.isBlank()||alice.equals(bob))throw new IllegalArgumentException("Distinct nonempty lab passwords required");
  var encoder=org.springframework.security.crypto.factory.PasswordEncoderFactories.createDelegatingPasswordEncoder();
  return new InMemoryUserDetailsManager(User.withUsername("alice").password(encoder.encode(alice)).roles("USER").build(),User.withUsername("bob").password(encoder.encode(bob)).roles("USER").build());
 }
}
