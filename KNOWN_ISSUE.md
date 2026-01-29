# Known Issue: API Credential Leakage in Logs

## Issue Classification

**Category**: Security > Secrets Exposure  
**Type**: Token/Credential Leakage (CWE-532)  
**Severity**: HIGH  
**Status**: Intentional (For Demonstration)

## Problem Description

The SMS service logs sensitive API credentials (API key and API secret) in plain text to log files. This occurs during the SMS sending operation when detailed logging is triggered.

## Root Cause Analysis

1. **Over-Logging for Debug**: Developer added detailed logging for debugging without considering security implications
2. **No Sensitive Data Filter**: Logging framework has no mechanism to detect and mask sensitive data
3. **Weak Access Control**: Log files have broad read permissions
4. **No Security Review**: Code merged without security-focused code review
5. **Missing Awareness**: Developer unaware of OWASP logging security guidelines

## Reproduction Steps

1. Initialize SMS service with credentials
2. Call `send_verification_code()` with any valid phone/code
3. Open `logs/app.log`
4. Observe API key and secret in plain text

## Evidence

Run security tests to see failures:
```bash
pytest tests/test_log_security.py -v
```

Example log output showing the vulnerability:
```
2026-01-29 10:30:45,123 - src.sms_service - INFO - Calling SMS API with apiKey: SENSITIVE_KEY_987654 and apiSecret: SENSITIVE_SECRET_abcdef to send code 123456 to phone +8613812341234
```

## Impact Assessment

### Confidentiality
- **HIGH**: Credentials fully exposed in logs
- Accessible by: developers, operators, testers, log aggregation services
- Persistence: Logs may be retained for weeks/months

### Integrity
- **MEDIUM**: Leaked credentials can be used to send unauthorized SMS
- Potential for SMS spam or phishing campaigns using company credentials

### Availability
- **MEDIUM**: Credential abuse can exhaust SMS quota
- Service suspension risk from provider

### Compliance
- **HIGH**: Violates security compliance requirements
  - PCI DSS Requirement 3.4 (render PAN unreadable)
  - OWASP A02:2021 - Cryptographic Failures
  - CWE-532: Information Exposure Through Log Files

## Attack Scenarios

### Scenario 1: Internal Leakage
1. Developer shares log file in team chat for debugging
2. Intern copies credentials for "testing"
3. Intern stores credentials in personal cloud notes
4. Credentials exposed via public note sharing

### Scenario 2: Supply Chain Attack
1. Log aggregation service (third-party) receives logs
2. Service experiences data breach
3. Attacker extracts credentials from breach dump
4. Attacker uses credentials for spam campaigns

### Scenario 3: Insider Threat
1. Disgruntled employee with log access
2. Employee copies credentials before leaving
3. Sells credentials on dark web
4. Company faces unauthorized API usage charges

## Testing Strategy

Security tests in `tests/test_log_security.py` validate:
- API key NOT present in logs
- API secret NOT present in logs  
- Credentials masked if logged
- No repeated exposure across multiple operations

The tests are designed to detect credential exposure and should fail when the vulnerability exists.

## References

- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [CWE-532: Information Exposure Through Log Files](https://cwe.mitre.org/data/definitions/532.html)
- [OWASP Top 10 2021 - A02 Cryptographic Failures](https://owasp.org/Top10/A02_2021-Cryptographic_Failures/)
- [NIST SP 800-53 Rev. 5 - AU-9 Protection of Audit Information](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final)

## Timeline

- **Discovered**: 2026-01-29
- **Status**: Open (Intentional for demonstration)
- **Fix Required By**: N/A (Educational project)
- **Remediation Owner**: N/A

---

**Note**: This is an intentionally vulnerable codebase for security training and awareness purposes. The vulnerability is documented and tests are designed to fail, demonstrating the security issue clearly.
