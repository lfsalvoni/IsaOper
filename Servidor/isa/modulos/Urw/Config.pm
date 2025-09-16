#!C:\perl\bin\perl.exe
#-----------------------------------------------------------------------------
# Nombre del módulo: Config
# Ubicación:		 Containers
# Descripción: 		 Archivo de configuración del módulo de Uruware
# Version:			 1.00
# Fecha de Release:	 25/09/2020
# Autor:			 Luciano Salvoni
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Urw::Config;

$ID_INDEP_UY = 23; 
$ID_ISB = 24;
$ID_TSOLIS = 30;
$ID_ISA_UY = 18;

$base_tango_urw[$ID_INDEP_UY]	= "INDEP_UY.dbo.";										##indep_uy
$base_tango_urw[$ID_ISB]		= "INDEPENDENT_BROKERAGE_SOLUTIONS_SA.dbo.";	##isb
$base_tango_urw[$ID_TSOLIS]		= "Tsolis_URU.dbo.";	##tsolis
$base_tango_urw[$ID_ISA_UY]		= "isa_UY.dbo.";	##ISA_UY

##URL php linux
 
##$path = "http://desarrollo.isa-agents.com.ar/"; ##prod
$path[$ID_INDEP_UY] 	= "http://uruweb.isa-agents.com.ar/"; ##prod_indep_uy
$path[$ID_ISB]			= "http://uruweb.isb-brokers.com.ar/"; ##prod_isb
$path[$ID_TSOLIS]		= "http://uruweb.navijetagents.com.ar/"; ##prod_tsolis
$path[$ID_ISA_UY]		= "http://uruweb-uy.isa-agents.com.ar/"; ##prod_isa_uy


1;
