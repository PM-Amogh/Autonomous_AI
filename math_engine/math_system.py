"""
MATHEMATICS SYSTEM - Symbolic computation, calculus, linear algebra, visualization
Complete mathematical computation engine
"""

import sympy
from sympy import *
from sympy.parsing.latex import parse_latex
from sympy.parsing.sympy_parser import parse_expr
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
import json

from config import Config

logger = logging.getLogger(__name__)

class MathSystem:
    def __init__(self):
        # Initialize common symbols
        self.symbols = {}
        self._init_common_symbols()
    
    def _init_common_symbols(self):
        """Initialize commonly used symbols"""
        common = ['x', 'y', 'z', 't', 'n', 'i', 'j', 'k',
                  'a', 'b', 'c', 'd', 'alpha', 'beta', 'theta', 'phi']
        
        for sym in common:
            self.symbols[sym] = symbols(sym)
    
    def parse_expression(self, expr_str: str) -> Any:
        """Parse string to SymPy expression"""
        try:
            # Try direct parsing first
            return parse_expr(expr_str, local_dict=self.symbols)
        except:
            try:
                # Try LaTeX parsing
                return parse_latex(expr_str)
            except:
                logger.error(f"Failed to parse expression: {expr_str}")
                return None
    
    def solve_equation(
        self,
        equation: str,
        variable: str = 'x',
        domain: str = 'complex'
    ) -> List:
        """
        Solve equation for variable
        domain: complex, real, positive, integer
        """
        try:
            expr = self.parse_expression(equation)
            if expr is None:
                return []
            
            var = symbols(variable)
            
            # Solve equation
            if domain == 'real':
                solutions = solve(expr, var, domain=S.Reals)
            elif domain == 'positive':
                solutions = solve(expr, var, domain=S.Reals)
                solutions = [sol for sol in solutions if sol > 0]
            elif domain == 'integer':
                solutions = solve(expr, var, domain=S.Integers)
            else:
                solutions = solve(expr, var)
            
            return [str(sol) for sol in solutions]
            
        except Exception as e:
            logger.error(f"Error solving equation: {e}")
            return []
    
    def solve_system(
        self,
        equations: List[str],
        variables: List[str]
    ) -> Dict:
        """Solve system of equations"""
        try:
            eq_list = [self.parse_expression(eq) for eq in equations]
            var_list = [symbols(v) for v in variables]
            
            solutions = solve(eq_list, var_list)
            
            if isinstance(solutions, dict):
                return {str(k): str(v) for k, v in solutions.items()}
            elif isinstance(solutions, list):
                return [
                    {str(k): str(v) for k, v in sol.items()}
                    for sol in solutions
                ]
            
            return {}
            
        except Exception as e:
            logger.error(f"Error solving system: {e}")
            return {}
    
    def differentiate(
        self,
        expression: str,
        variable: str = 'x',
        order: int = 1
    ) -> str:
        """Calculate derivative"""
        try:
            expr = self.parse_expression(expression)
            var = symbols(variable)
            
            result = diff(expr, var, order)
            return str(result)
            
        except Exception as e:
            logger.error(f"Error differentiating: {e}")
            return ""
    
    def integrate(
        self,
        expression: str,
        variable: str = 'x',
        limits: Tuple = None,
        definite: bool = False
    ) -> str:
        """
        Calculate integral
        limits: (lower, upper) for definite integral
        """
        try:
            expr = self.parse_expression(expression)
            var = symbols(variable)
            
            if definite and limits:
                result = integrate(expr, (var, limits[0], limits[1]))
            else:
                result = integrate(expr, var)
            
            return str(result)
            
        except Exception as e:
            logger.error(f"Error integrating: {e}")
            return ""
    
    def calculate_limit(
        self,
        expression: str,
        variable: str = 'x',
        point: str = '0',
        direction: str = '+-'
    ) -> str:
        """
        Calculate limit
        direction: '+', '-', or '+-' for both sides
        """
        try:
            expr = self.parse_expression(expression)
            var = symbols(variable)
            pt = self.parse_expression(point)
            
            result = limit(expr, var, pt, direction)
            return str(result)
            
        except Exception as e:
            logger.error(f"Error calculating limit: {e}")
            return ""
    
    def taylor_series(
        self,
        expression: str,
        variable: str = 'x',
        point: str = '0',
        order: int = 5
    ) -> str:
        """Calculate Taylor series expansion"""
        try:
            expr = self.parse_expression(expression)
            var = symbols(variable)
            pt = self.parse_expression(point)
            
            result = series(expr, var, pt, n=order + 1)
            return str(result)
            
        except Exception as e:
            logger.error(f"Error calculating series: {e}")
            return ""
    
    def simplify_expression(self, expression: str) -> str:
        """Simplify mathematical expression"""
        try:
            expr = self.parse_expression(expression)
            result = simplify(expr)
            return str(result)
        except Exception as e:
            logger.error(f"Error simplifying: {e}")
            return expression
    
    def factor_expression(self, expression: str) -> str:
        """Factor expression"""
        try:
            expr = self.parse_expression(expression)
            result = factor(expr)
            return str(result)
        except Exception as e:
            return expression
    
    def expand_expression(self, expression: str) -> str:
        """Expand expression"""
        try:
            expr = self.parse_expression(expression)
            result = expand(expr)
            return str(result)
        except Exception as e:
            return expression
    
    def matrix_operations(
        self,
        operation: str,
        matrix_a: List[List[float]],
        matrix_b: List[List[float]] = None
    ) -> Any:
        """
        Perform matrix operations
        operation: determinant, inverse, eigenvalues, eigenvectors, multiply, add
        """
        try:
            mat_a = Matrix(matrix_a)
            
            if operation == 'determinant':
                return float(mat_a.det())
            
            elif operation == 'inverse':
                return mat_a.inv().tolist()
            
            elif operation == 'eigenvalues':
                eigenvals = mat_a.eigenvals()
                return {str(k): v for k, v in eigenvals.items()}
            
            elif operation == 'eigenvectors':
                eigenvects = mat_a.eigenvects()
                result = []
                for eigenval, multiplicity, eigenvect in eigenvects:
                    result.append({
                        'eigenvalue': str(eigenval),
                        'multiplicity': multiplicity,
                        'eigenvectors': [v.tolist() for v in eigenvect]
                    })
                return result
            
            elif operation == 'transpose':
                return mat_a.T.tolist()
            
            elif operation == 'rank':
                return mat_a.rank()
            
            elif operation == 'trace':
                return float(mat_a.trace())
            
            elif matrix_b is not None:
                mat_b = Matrix(matrix_b)
                
                if operation == 'multiply':
                    return (mat_a * mat_b).tolist()
                elif operation == 'add':
                    return (mat_a + mat_b).tolist()
                elif operation == 'subtract':
                    return (mat_a - mat_b).tolist()
            
            return None
            
        except Exception as e:
            logger.error(f"Matrix operation error: {e}")
            return None
    
    def solve_differential_equation(
        self,
        equation: str,
        function: str = 'y',
        variable: str = 'x',
        initial_conditions: Dict = None
    ) -> str:
        """Solve differential equation"""
        try:
            f = symbols(function, cls=Function)
            var = symbols(variable)
            
            # Parse the equation
            eq = self.parse_expression(equation)
            
            # Solve
            if initial_conditions:
                ics = {
                    symbols(k): v
                    for k, v in initial_conditions.items()
                }
                solution = dsolve(eq, f(var), ics=ics)
            else:
                solution = dsolve(eq, f(var))
            
            return str(solution)
            
        except Exception as e:
            logger.error(f"Error solving DE: {e}")
            return ""
    
    def numerical_integration(
        self,
        expression: str,
        lower: float,
        upper: float,
        variable: str = 'x',
        method: str = 'quad'
    ) -> float:
        """Numerical integration"""
        try:
            from scipy import integrate
            
            expr = self.parse_expression(expression)
            var = symbols(variable)
            
            # Convert to lambda function
            f = lambdify(var, expr, 'numpy')
            
            if method == 'quad':
                result, error = integrate.quad(f, lower, upper)
                return result
            elif method == 'simpson':
                x = np.linspace(lower, upper, 1000)
                y = f(x)
                return integrate.simpson(y, x)
            
        except Exception as e:
            logger.error(f"Numerical integration error: {e}")
            return 0.0
    
    def generate_plot_data(
        self,
        expression: str,
        variable: str = 'x',
        x_range: Tuple = (-10, 10),
        points: int = None
    ) -> Dict:
        """Generate data for plotting"""
        points = points or Config.PLOT_RESOLUTION
        
        try:
            expr = self.parse_expression(expression)
            var = symbols(variable)
            
            # Convert to numpy function
            f = lambdify(var, expr, 'numpy')
            
            # Generate x values
            x_vals = np.linspace(x_range[0], x_range[1], points)
            
            # Calculate y values
            y_vals = f(x_vals)
            
            return {
                'x': x_vals.tolist(),
                'y': y_vals.tolist(),
                'expression': str(expr)
            }
            
        except Exception as e:
            logger.error(f"Plot generation error: {e}")
            return {'x': [], 'y': []}
    
    def generate_3d_plot_data(
        self,
        expression: str,
        x_range: Tuple = (-5, 5),
        y_range: Tuple = (-5, 5),
        points: int = 50
    ) -> Dict:
        """Generate 3D surface plot data"""
        try:
            x, y = symbols('x y')
            expr = self.parse_expression(expression)
            
            # Convert to numpy function
            f = lambdify((x, y), expr, 'numpy')
            
            # Generate mesh
            x_vals = np.linspace(x_range[0], x_range[1], points)
            y_vals = np.linspace(y_range[0], y_range[1], points)
            X, Y = np.meshgrid(x_vals, y_vals)
            
            # Calculate Z values
            Z = f(X, Y)
            
            return {
                'x': X.tolist(),
                'y': Y.tolist(),
                'z': Z.tolist(),
                'expression': str(expr)
            }
            
        except Exception as e:
            logger.error(f"3D plot generation error: {e}")
            return {'x': [], 'y': [], 'z': []}
    
    def calculate_statistics(self, data: List[float]) -> Dict:
        """Calculate statistical measures"""
        try:
            arr = np.array(data)
            
            return {
                'mean': float(np.mean(arr)),
                'median': float(np.median(arr)),
                'std_dev': float(np.std(arr)),
                'variance': float(np.var(arr)),
                'min': float(np.min(arr)),
                'max': float(np.max(arr)),
                'range': float(np.max(arr) - np.min(arr)),
                'q1': float(np.percentile(arr, 25)),
                'q3': float(np.percentile(arr, 75)),
                'iqr': float(np.percentile(arr, 75) - np.percentile(arr, 25))
            }
        except Exception as e:
            logger.error(f"Statistics error: {e}")
            return {}
    
    def linear_regression(
        self,
        x_data: List[float],
        y_data: List[float]
    ) -> Dict:
        """Perform linear regression"""
        try:
            x = np.array(x_data)
            y = np.array(y_data)
            
            # Calculate coefficients
            A = np.vstack([x, np.ones(len(x))]).T
            m, c = np.linalg.lstsq(A, y, rcond=None)[0]
            
            # Calculate R^2
            y_pred = m * x + c
            ss_res = np.sum((y - y_pred) ** 2)
            ss_tot = np.sum((y - np.mean(y)) ** 2)
            r_squared = 1 - (ss_res / ss_tot)
            
            return {
                'slope': float(m),
                'intercept': float(c),
                'equation': f'y = {m:.4f}x + {c:.4f}',
                'r_squared': float(r_squared)
            }
            
        except Exception as e:
            logger.error(f"Linear regression error: {e}")
            return {}
