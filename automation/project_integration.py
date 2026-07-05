"""
PROJECT INTEGRATION - GitHub and VSCode integration
Understand user's projects and complete pending work
"""

import os
import json
import subprocess
from pathlib import Path
from typing import List, Dict, Optional
import logging
from datetime import datetime
import requests

from config import Config

logger = logging.getLogger(__name__)

class ProjectIntegration:
    def __init__(self, memory_system):
        self.memory = memory_system
        self.github_token = None
        self.vscode_workspace = None
    
    def set_github_token(self, token: str):
        """Set GitHub personal access token"""
        self.github_token = token
        logger.info("GitHub token configured")
    
    def get_github_repos(self, username: str) -> List[Dict]:
        """Get user's GitHub repositories"""
        try:
            headers = {}
            if self.github_token:
                headers['Authorization'] = f'token {self.github_token}'
            
            url = f"https://api.github.com/users/{username}/repos"
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                repos = response.json()
                return [{
                    'name': repo['name'],
                    'full_name': repo['full_name'],
                    'description': repo.get('description'),
                    'language': repo.get('language'),
                    'url': repo['html_url'],
                    'clone_url': repo['clone_url'],
                    'updated_at': repo['updated_at'],
                    'open_issues': repo.get('open_issues_count', 0)
                } for repo in repos]
        
        except Exception as e:
            logger.error(f"GitHub repos error: {e}")
        
        return []
    
    def clone_repo(self, repo_url: str, destination: str = None) -> bool:
        """Clone GitHub repository"""
        try:
            if not destination:
                destination = Path.home() / "Projects" / repo_url.split('/')[-1].replace('.git', '')
            
            destination = Path(destination)
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            cmd = f"git clone {repo_url} {destination}"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Cloned repo to {destination}")
                
                # Track in memory
                self.memory.track_project(
                    name=destination.name,
                    path=str(destination),
                    description=f"Cloned from {repo_url}"
                )
                
                return True
        
        except Exception as e:
            logger.error(f"Clone error: {e}")
        
        return False
    
    def analyze_project_structure(self, project_path: str) -> Dict:
        """Analyze project directory structure"""
        path = Path(project_path)
        
        if not path.exists():
            return {'error': 'Path does not exist'}
        
        analysis = {
            'name': path.name,
            'path': str(path),
            'language': None,
            'files': [],
            'structure': {},
            'todo_items': [],
            'dependencies': []
        }
        
        # Detect language
        if (path / 'package.json').exists():
            analysis['language'] = 'JavaScript/Node.js'
            analysis['dependencies'] = self._parse_package_json(path / 'package.json')
        
        elif (path / 'requirements.txt').exists():
            analysis['language'] = 'Python'
            analysis['dependencies'] = self._parse_requirements(path / 'requirements.txt')
        
        elif (path / 'pom.xml').exists():
            analysis['language'] = 'Java/Maven'
        
        elif (path / 'Cargo.toml').exists():
            analysis['language'] = 'Rust'
        
        # Count files by extension
        extensions = {}
        for file in path.rglob('*'):
            if file.is_file() and not any(p.startswith('.') for p in file.parts):
                ext = file.suffix.lower()
                extensions[ext] = extensions.get(ext, 0) + 1
                
                # Check for TODO comments
                if ext in ['.py', '.js', '.java', '.cpp', '.c', '.rs', '.go']:
                    todos = self._find_todos(file)
                    analysis['todo_items'].extend(todos)
        
        analysis['file_counts'] = extensions
        
        # Calculate total lines of code
        code_extensions = ['.py', '.js', '.java', '.cpp', '.c', '.rs', '.go', '.ts', '.jsx', '.tsx']
        total_lines = 0
        
        for ext in code_extensions:
            for file in path.rglob(f'*{ext}'):
                try:
                    total_lines += len(file.read_text(errors='ignore').splitlines())
                except:
                    pass
        
        analysis['total_lines_of_code'] = total_lines
        
        # Update memory
        self.memory.track_project(
            name=path.name,
            path=str(path),
            language=analysis['language'],
            description=f"{total_lines} lines of code"
        )
        
        return analysis
    
    def _parse_package_json(self, filepath: Path) -> List[str]:
        """Parse package.json dependencies"""
        try:
            data = json.loads(filepath.read_text())
            deps = list(data.get('dependencies', {}).keys())
            dev_deps = list(data.get('devDependencies', {}).keys())
            return deps + dev_deps
        except:
            return []
    
    def _parse_requirements(self, filepath: Path) -> List[str]:
        """Parse requirements.txt"""
        try:
            lines = filepath.read_text().splitlines()
            return [line.split('==')[0].split('>=')[0].strip() 
                   for line in lines if line.strip() and not line.startswith('#')]
        except:
            return []
    
    def _find_todos(self, filepath: Path) -> List[Dict]:
        """Find TODO comments in file"""
        todos = []
        
        try:
            content = filepath.read_text(errors='ignore')
            lines = content.splitlines()
            
            for i, line in enumerate(lines, 1):
                if 'TODO' in line or 'FIXME' in line or 'HACK' in line:
                    todos.append({
                        'file': str(filepath),
                        'line': i,
                        'text': line.strip()
                    })
        except:
            pass
        
        return todos
    
    def get_git_status(self, project_path: str) -> Dict:
        """Get Git status of project"""
        try:
            cwd = Path(project_path)
            
            # Check if it's a git repo
            if not (cwd / '.git').exists():
                return {'error': 'Not a git repository'}
            
            # Get status
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                cwd=cwd,
                capture_output=True,
                text=True
            )
            
            # Get current branch
            branch_result = subprocess.run(
                ['git', 'branch', '--show-current'],
                cwd=cwd,
                capture_output=True,
                text=True
            )
            
            # Parse status
            status_lines = result.stdout.splitlines()
            
            modified = []
            untracked = []
            staged = []
            
            for line in status_lines:
                if line.startswith(' M'):
                    modified.append(line[3:])
                elif line.startswith('??'):
                    untracked.append(line[3:])
                elif line.startswith('M '):
                    staged.append(line[3:])
            
            return {
                'branch': branch_result.stdout.strip(),
                'modified': modified,
                'untracked': untracked,
                'staged': staged,
                'clean': len(status_lines) == 0
            }
        
        except Exception as e:
            logger.error(f"Git status error: {e}")
            return {'error': str(e)}
    
    def commit_changes(
        self,
        project_path: str,
        message: str,
        add_all: bool = True
    ) -> bool:
        """Commit changes to Git"""
        try:
            cwd = Path(project_path)
            
            if add_all:
                subprocess.run(['git', 'add', '.'], cwd=cwd, check=True)
            
            subprocess.run(['git', 'commit', '-m', message], cwd=cwd, check=True)
            
            logger.info(f"Committed changes: {message}")
            return True
        
        except Exception as e:
            logger.error(f"Commit error: {e}")
            return False
    
    def find_vscode_workspaces(self) -> List[str]:
        """Find VSCode workspace files"""
        workspaces = []
        
        # Common VSCode workspace locations
        search_paths = [
            Path.home() / "Projects",
            Path.home() / "Documents",
            Path.home() / "Code"
        ]
        
        for search_path in search_paths:
            if search_path.exists():
                for workspace in search_path.rglob('*.code-workspace'):
                    workspaces.append(str(workspace))
        
        return workspaces
    
    def analyze_code_file(self, filepath: str) -> Dict:
        """Analyze a code file"""
        path = Path(filepath)
        
        if not path.exists():
            return {'error': 'File not found'}
        
        try:
            content = path.read_text()
            lines = content.splitlines()
            
            analysis = {
                'file': str(path),
                'language': self._detect_language(path.suffix),
                'lines': len(lines),
                'blank_lines': sum(1 for line in lines if not line.strip()),
                'comments': self._count_comments(lines, path.suffix),
                'functions': self._extract_functions(content, path.suffix),
                'imports': self._extract_imports(content, path.suffix),
                'todos': self._find_todos(path)
            }
            
            return analysis
        
        except Exception as e:
            logger.error(f"Code analysis error: {e}")
            return {'error': str(e)}
    
    def _detect_language(self, extension: str) -> str:
        """Detect programming language from extension"""
        lang_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.java': 'Java',
            '.cpp': 'C++',
            '.c': 'C',
            '.rs': 'Rust',
            '.go': 'Go',
            '.rb': 'Ruby',
            '.php': 'PHP'
        }
        return lang_map.get(extension.lower(), 'Unknown')
    
    def _count_comments(self, lines: List[str], extension: str) -> int:
        """Count comment lines"""
        comment_chars = {
            '.py': '#',
            '.js': '//',
            '.java': '//',
            '.cpp': '//',
            '.rs': '//'
        }
        
        char = comment_chars.get(extension.lower(), '#')
        return sum(1 for line in lines if line.strip().startswith(char))
    
    def _extract_functions(self, content: str, extension: str) -> List[str]:
        """Extract function names (simplified)"""
        functions = []
        
        if extension == '.py':
            import re
            matches = re.findall(r'def\s+(\w+)\s*\(', content)
            functions = matches
        
        elif extension in ['.js', '.ts']:
            import re
            matches = re.findall(r'function\s+(\w+)\s*\(', content)
            const_funcs = re.findall(r'const\s+(\w+)\s*=\s*\(', content)
            functions = matches + const_funcs
        
        return functions
    
    def _extract_imports(self, content: str, extension: str) -> List[str]:
        """Extract import statements"""
        imports = []
        lines = content.splitlines()
        
        for line in lines:
            line = line.strip()
            
            if extension == '.py' and (line.startswith('import ') or line.startswith('from ')):
                imports.append(line)
            
            elif extension in ['.js', '.ts'] and line.startswith('import '):
                imports.append(line)
        
        return imports
