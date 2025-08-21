import re
import requests
import tldextract
import whois
from urllib.parse import urlparse
from datetime import datetime


class URLAnalyzer:
    def __init__(self, url):
        self.url = url
        self.parsed_url = urlparse(url)
        self.domain_info = tldextract.extract(url)
        self.results = {
            'url': url,
            'is_malicious': False,
            'warnings': [],
            'analysis': {}
        }

    def check_url_length(self):
        """Long URLs are often suspicious"""
        if len(self.url) > 75:
            self.results['warnings'].append("URL is unusually long")
            self.results['analysis']['url_length'] = len(self.url)

    def check_shortened(self):
        """Check if URL uses shortening services"""
        shorteners = ['bit.ly', 'goo.gl', 'tinyurl', 'ow.ly', 't.co', 'is.gd']
        for service in shorteners:
            if service in self.url:
                self.results['warnings'].append(f"URL uses shortening service ({service})")
                self.results['analysis']['shortener'] = service
                break

    def check_special_chars(self):
        """Excessive special characters can be suspicious"""
        special_chars = re.findall(r'[^\w\-\.\/\:]', self.url)
        if len(special_chars) > 3:
            self.results['warnings'].append("URL contains excessive special characters")
            self.results['analysis']['special_chars'] = len(special_chars)

    def check_ip_address(self):
        """URLs with IP addresses instead of domains are suspicious"""
        ip_pattern = r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'
        if re.search(ip_pattern, self.url):
            self.results['warnings'].append("URL contains IP address instead of domain")
            self.results['analysis']['contains_ip'] = True

    def check_domain_age(self):
        """Newly registered domains are more likely to be malicious"""
        try:
            domain = self.domain_info.registered_domain
            if not domain:  # If we can't extract domain
                return

            domain_info = whois.whois(domain)
            if domain_info.creation_date:
                if isinstance(domain_info.creation_date, list):
                    creation_date = domain_info.creation_date[0]
                else:
                    creation_date = domain_info.creation_date

                age = (datetime.now() - creation_date).days
                if age < 30:  # Less than 30 days old
                    self.results['warnings'].append(f"Domain is very new ({age} days)")
                    self.results['analysis']['domain_age_days'] = age
        except Exception as e:
            self.results['warnings'].append(f"Could not check domain age: {str(e)}")

    def check_https(self):
        """Check if URL uses HTTPS"""
        if self.parsed_url.scheme != 'https':
            self.results['warnings'].append("URL does not use HTTPS")
            self.results['analysis']['uses_https'] = False

    def check_suspicious_keywords(self):
        """Check for common phishing keywords in domain"""
        keywords = ['login', 'account', 'verify', 'secure', 'bank', 'paypal', 'update']
        for keyword in keywords:
            if keyword in self.url.lower():
                self.results['warnings'].append(f"URL contains suspicious keyword: {keyword}")
                self.results['analysis']['suspicious_keywords'] = True
                break

    def check_subdomains(self):
        """Excessive subdomains can be suspicious"""
        if len(self.domain_info.subdomain.split('.')) > 2:
            self.results['warnings'].append("URL has excessive subdomains")
            self.results['analysis']['subdomain_count'] = len(self.domain_info.subdomain.split('.'))

    def analyze(self):
        """Run all checks"""
        self.check_url_length()
        self.check_shortened()
        self.check_special_chars()
        self.check_ip_address()
        self.check_domain_age()
        self.check_https()
        self.check_suspicious_keywords()
        self.check_subdomains()

        # If we have warnings, mark as potentially malicious
        if self.results['warnings']:
            self.results['is_malicious'] = True

        return self.results