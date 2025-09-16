#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Ope::OpeListado;


# use Spreadsheet::WriteExcel;
# use Spreadsheet::WriteExcel::Utility;

my $conexionbd = Std::BD->conecto(); 

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
##my $id_puerto_input		= $param->getparam("puerto");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------

my $txt_errores = "";
my $arreglooperaciones ;
my $cantoperaciones = 0;

my $opelistaux	= Ope::OpeListado->new($conexionbd->conexion());

$opelistaux->ArmoArchivos();

 1;

