class VisualizationExporter:
    """Sistema de exportación para herramientas de visualización científica"""
    
    async def export_for_visualization(self, 
                                     analysis_type: str,
                                     format: str = "json") -> Dict[str, Any]:
        """
        Exporta datos en formatos compatibles con herramientas de
        visualización científica como Tableau, Matplotlib, D3.js.
        """
        if analysis_type == "similarity_network":
            return await self._export_similarity_network(format)
        elif analysis_type == "parameter_space":
            return await self._export_parameter_space(format)
        elif analysis_type == "temporal_evolution":
            return await self._export_temporal_evolution(format)
        
        raise ValueError(f"Tipo de análisis no soportado: {analysis_type}")
    
    async def _export_similarity_network(self, format: str) -> Dict[str, Any]:
        """Exporta datos para visualización de redes de similitud"""
        # Obtener matriz de similitud
        similarity_matrix = await self._calculate_similarity_matrix()
        
        # Preparar datos para herramientas de red
        network_data = {
            "nodes": self._prepare_network_nodes(),
            "links": self._prepare_network_links(similarity_matrix),
            "metadata": self._get_network_metadata()
        }
        
        return self._format_export(network_data, format)