class MethodValidator:
    """Sistema de validación cruzada de métodos de descubrimiento"""
    
    async def compare_discovery_methods(self):
        """
        Compara la efectividad de diferentes métodos de descubrimiento
        en diferentes regiones del espacio de parámetros.
        """
        methods = ["Transit", "Radial Velocity", "Microlensing", "Direct Imaging"]
        method_comparison = {}
        
        for method in methods:
            # Obtener planetas descubiertos por cada método
            method_planets = await self.vector_db.get_planets_by_method(method)
            
            if method_planets:
                vectors = [p['vector'] for p in method_planets]
                
                # Analizar propiedades características
                method_analysis = {
                    "planet_count": len(method_planets),
                    "parameter_space_coverage": self._analyze_parameter_coverage(vectors),
                    "detection_efficiency": self._estimate_detection_efficiency(method, vectors),
                    "completeness_limits": self._calculate_completeness_limits(method, vectors)
                }
                
                method_comparison[method] = method_analysis
        
        return self._synthesize_method_comparison(method_comparison)