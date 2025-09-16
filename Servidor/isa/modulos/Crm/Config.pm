#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre del módulo: Config
# Ubicación:		 Operaciones
# Descripción: 		 Archivo de configuración del módulo de Crm
# Version:			 1.00
# Fecha de Release:	 08 de Agosto de 2017
# Autor:			 Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Crm::Config;

### Variables de entornos
#$base_reclamo="CRM2016_MSCRM";
$base_reclamo="CRM2016_MSCRM";
#$base_reclamo="CrmTest_MSCRM";
#-----------------------------------------------------------------------------
# Path a log de Errores Interfaz
#-----------------------------------------------------------------------------
###my $fileError = '\\isaglobal-FS01\Interfaz-CRM-ISA\Dev\Errores';
my $PathErrores = 'Z:\Errores\'';
#-----------------------------------------------------------------------------
# Definición de Templates (Plantillas) de Emails
#-----------------------------------------------------------------------------
$tempsmailoperaciones		= $Std::Config::directorioraiz . "/tempmails";

1;
