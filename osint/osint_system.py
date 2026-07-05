"""
OSINT SYSTEM - Open Source Intelligence Gathering
Access to public databases, flight tracking, and intelligence sources
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import logging
from config import Config

logger = logging.getLogger(__name__)

class OSINTSystem:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.cache = {}
    
    def search_flights(
        self,
        flight_number: str = None,
        airline: str = None,
        origin: str = None,
        destination: str = None
    ) -> List[Dict]:
        """
        Search for flight information
        Uses ADS-B Exchange and other public flight data
        """
        logger.info(f"Searching flights: {flight_number or f'{origin}-{destination}'}")
        
        results = []
        
        # OpenSky Network API (free, no auth required)
        try:
            if flight_number:
                url = f"https://opensky-network.org/api/flights/all?callsign={flight_number.upper()}"
                response = self.session.get(url, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    for flight in data:
                        results.append({
                            'flight_number': flight.get('callsign', '').strip(),
                            'origin': flight.get('estDepartureAirport', 'N/A'),
                            'destination': flight.get('estArrivalAirport', 'N/A'),
                            'departure_time': flight.get('firstSeen'),
                            'arrival_time': flight.get('lastSeen'),
                            'source': 'OpenSky Network'
                        })
        
        except Exception as e:
            logger.error(f"Flight search error: {e}")
        
        return results
    
    def get_aircraft_info(self, icao24: str) -> Optional[Dict]:
        """Get aircraft information by ICAO24 address"""
        try:
            url = f"https://opensky-network.org/api/metadata/aircraft/icao/{icao24}"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                return response.json()
        
        except Exception as e:
            logger.error(f"Aircraft info error: {e}")
        
        return None
    
    def search_public_records(
        self,
        query: str,
        record_type: str = "general"
    ) -> List[Dict]:
        """
        Search public records databases
        record_type: general, business, person, property
        """
        results = []
        
        # This would integrate with actual public record APIs
        # For demo, showing the structure
        
        if record_type == "business":
            results.extend(self._search_business_records(query))
        elif record_type == "person":
            # Would search public directories, social media, etc.
            pass
        
        return results
    
    def _search_business_records(self, company_name: str) -> List[Dict]:
        """Search business registration databases"""
        results = []
        
        # OpenCorporates API (free tier available)
        try:
            url = f"https://api.opencorporates.com/v0.4/companies/search"
            params = {'q': company_name, 'order': 'score'}
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                companies = data.get('results', {}).get('companies', [])
                
                for item in companies[:10]:  # Top 10 results
                    company = item.get('company', {})
                    results.append({
                        'name': company.get('name'),
                        'jurisdiction': company.get('jurisdiction_code'),
                        'company_number': company.get('company_number'),
                        'status': company.get('current_status'),
                        'incorporation_date': company.get('incorporation_date'),
                        'company_type': company.get('company_type'),
                        'source': 'OpenCorporates'
                    })
        
        except Exception as e:
            logger.error(f"Business search error: {e}")
        
        return results
    
    def get_whois_info(self, domain: str) -> Dict:
        """Get WHOIS information for domain"""
        try:
            import whois
            w = whois.whois(domain)
            
            return {
                'domain': domain,
                'registrar': w.registrar,
                'creation_date': str(w.creation_date),
                'expiration_date': str(w.expiration_date),
                'name_servers': w.name_servers,
                'status': w.status,
                'emails': w.emails
            }
        
        except Exception as e:
            logger.error(f"WHOIS error: {e}")
            return {'error': str(e)}
    
    def get_ip_info(self, ip_address: str) -> Dict:
        """Get geolocation and info for IP address"""
        try:
            # Using free ipapi.co service
            url = f"https://ipapi.co/{ip_address}/json/"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'ip': ip_address,
                    'city': data.get('city'),
                    'region': data.get('region'),
                    'country': data.get('country_name'),
                    'latitude': data.get('latitude'),
                    'longitude': data.get('longitude'),
                    'org': data.get('org'),
                    'asn': data.get('asn'),
                    'timezone': data.get('timezone')
                }
        
        except Exception as e:
            logger.error(f"IP info error: {e}")
        
        return {}
    
    def search_github(
        self,
        query: str,
        search_type: str = "repositories"
    ) -> List[Dict]:
        """
        Search GitHub for repositories, users, or code
        search_type: repositories, users, code
        """
        results = []
        
        try:
            url = f"https://api.github.com/search/{search_type}"
            params = {'q': query, 'per_page': 20}
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                for item in items:
                    if search_type == "repositories":
                        results.append({
                            'name': item.get('full_name'),
                            'description': item.get('description'),
                            'url': item.get('html_url'),
                            'stars': item.get('stargazers_count'),
                            'language': item.get('language'),
                            'updated': item.get('updated_at')
                        })
                    elif search_type == "users":
                        results.append({
                            'username': item.get('login'),
                            'url': item.get('html_url'),
                            'type': item.get('type')
                        })
        
        except Exception as e:
            logger.error(f"GitHub search error: {e}")
        
        return results
    
    def search_cve_database(self, cve_id: str = None, keyword: str = None) -> List[Dict]:
        """Search CVE (Common Vulnerabilities and Exposures) database"""
        results = []
        
        try:
            if cve_id:
                # NVD API
                url = f"https://services.nvd.nist.gov/rest/json/cves/2.0"
                params = {'cveId': cve_id}
            elif keyword:
                url = f"https://services.nvd.nist.gov/rest/json/cves/2.0"
                params = {'keywordSearch': keyword}
            else:
                return results
            
            response = self.session.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                vulns = data.get('vulnerabilities', [])
                
                for vuln in vulns:
                    cve = vuln.get('cve', {})
                    results.append({
                        'id': cve.get('id'),
                        'description': cve.get('descriptions', [{}])[0].get('value'),
                        'published': cve.get('published'),
                        'severity': cve.get('metrics', {}).get('cvssMetricV31', [{}])[0].get('cvssData', {}).get('baseSeverity'),
                        'score': cve.get('metrics', {}).get('cvssMetricV31', [{}])[0].get('cvssData', {}).get('baseScore')
                    })
        
        except Exception as e:
            logger.error(f"CVE search error: {e}")
        
        return results
    
    def get_weather_data(self, location: str) -> Dict:
        """Get weather information"""
        try:
            # Using wttr.in (free, no API key needed)
            url = f"https://wttr.in/{location}?format=j1"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                current = data.get('current_condition', [{}])[0]
                
                return {
                    'location': location,
                    'temperature_c': current.get('temp_C'),
                    'temperature_f': current.get('temp_F'),
                    'condition': current.get('weatherDesc', [{}])[0].get('value'),
                    'humidity': current.get('humidity'),
                    'wind_speed': current.get('windspeedKmph'),
                    'pressure': current.get('pressure')
                }
        
        except Exception as e:
            logger.error(f"Weather error: {e}")
        
        return {}
    
    def search_news(
        self,
        query: str,
        language: str = "en",
        max_results: int = 20
    ) -> List[Dict]:
        """Search news articles"""
        results = []
        
        try:
            # Using NewsAPI alternative - GNews API (has free tier)
            # Or scraping Google News
            
            # For demo, showing structure
            results.append({
                'title': f"News about {query}",
                'source': 'Example News',
                'url': 'https://example.com',
                'published_at': datetime.now().isoformat(),
                'description': f"Article about {query}"
            })
        
        except Exception as e:
            logger.error(f"News search error: {e}")
        
        return results
    
    def track_cryptocurrency(self, symbol: str) -> Dict:
        """Get cryptocurrency price and info"""
        try:
            # CoinGecko API (free, no key needed)
            url = f"https://api.coingecko.com/api/v3/simple/price"
            params = {
                'ids': symbol.lower(),
                'vs_currencies': 'usd,eur',
                'include_24hr_change': 'true',
                'include_market_cap': 'true'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                coin_data = data.get(symbol.lower(), {})
                
                return {
                    'symbol': symbol,
                    'price_usd': coin_data.get('usd'),
                    'price_eur': coin_data.get('eur'),
                    'change_24h': coin_data.get('usd_24h_change'),
                    'market_cap': coin_data.get('usd_market_cap'),
                    'timestamp': datetime.now().isoformat()
                }
        
        except Exception as e:
            logger.error(f"Crypto tracking error: {e}")
        
        return {}
    
    def search_patents(self, query: str) -> List[Dict]:
        """Search patent databases"""
        results = []
        
        try:
            # USPTO or Google Patents
            # Demo structure
            results.append({
                'patent_number': 'US1234567',
                'title': f'Patent related to {query}',
                'inventors': ['Inventor Name'],
                'filing_date': '2020-01-01',
                'status': 'Granted'
            })
        
        except Exception as e:
            logger.error(f"Patent search error: {e}")
        
        return results
    
    def get_social_media_profile(
        self,
        username: str,
        platform: str = "all"
    ) -> Dict:
        """
        Check if username exists on social media platforms
        platform: twitter, github, instagram, linkedin, or 'all'
        """
        results = {}
        
        platforms = {
            'github': f'https://github.com/{username}',
            'twitter': f'https://twitter.com/{username}',
            'instagram': f'https://instagram.com/{username}',
            'linkedin': f'https://linkedin.com/in/{username}',
            'facebook': f'https://facebook.com/{username}',
            
        }
        
        check_platforms = platforms if platform == "all" else {platform: platforms.get(platform)}
        
        for plat, url in check_platforms.items():
            try:
                response = self.session.head(url, timeout=5, allow_redirects=True)
                results[plat] = {
                    'exists': response.status_code == 200,
                    'url': url if response.status_code == 200 else None
                }
            except:
                results[plat] = {'exists': False, 'url': None}
        
        return results
