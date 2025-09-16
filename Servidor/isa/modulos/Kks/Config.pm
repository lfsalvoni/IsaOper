#!C:\perl\bin\perl.exe
#-----------------------------------------------------------------------------
# Nombre del módulo: Config
# Descripción: 		 Archivo de configuración del módulo de Krikos
# Version:			 1.00
# Autor:			 Luciano Salvoni
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Kks::Config;

#-----------------------------------------------------------------------------
# Definición de Directorios
#-----------------------------------------------------------------------------
$dirkrikos		= $Std::Config::directorioraiz . "/kks/plantillas";
#-----------------------------------------------------------------------------
# Definición de Formularios
#-----------------------------------------------------------------------------
$formcomprobantes		= $dirkrikos . "/formcomprobantes.html";
$formcomprobanteserr	= $dirkrikos . "/formcomprobanteserr.html";
#-----------------------------------------------------------------------------
# Definición de CGIS
#-----------------------------------------------------------------------------
$cgikks			= $Std::Config::urlcgibin . "/kks";
$cgikkscmp		= $cgikks . "/kks_comprobantes.cgi";
$cgikkscmperr	= $cgikks . "/kks_comprobantes_err.cgi";
#-----------------------------------------------------------------------------
# rutas
#-----------------------------------------------------------------------------
$afip_file = "'//10.32.4.4/KrikosDMS/FCE_Listado/Documentos/Download/Factura de Credito - Archivo Listado FCRED/'";
$folder_afip_file = "\\\\10.32.4.4\\KrikosDMS\\FCE_Listado\\Documentos\\Download\\Factura de Credito - Archivo Listado FCRED\\";
$insert_file = "G:\\Servidor\\isa\\public_html\\cgi-bin\\kks\\krikos_insert.csv";
$csv_file = "G:\\Servidor\\isa\\public_html\\kks_csv\\";
$upload_file = "\\\\10.32.4.4\\KrikosDMS\\FCE_ACCIONES\\Documentos\\Upload\\";
$hist_folder = "\\\\10.32.4.4\\KrikosDMS\\FCE_Listado\\Documentos\\Download\\Factura de Credito - Archivo Listado FCRED\\hist\\";

1;																			  