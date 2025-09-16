#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Std::BD_prueba;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Documento;
use Ope::Prestador;
use Std::HTMLObject;
use Tango::Factura;
use Tango::NC;
use Crm::Reclamo;
use Crm::Config;
use Mail::Sendmail;
use MIME::QuotedPrint;
use MIME::Base64;

my $dsnprueba="DBI:ODBC:PostgrePortal";
my $usernameprueba="isa";
my $passwordprueba="mpg4isa";

my $conexionbd =  Std::BD_prueba->conectoPrueba(); 
my $query      = Std::Query->new( $conexionbd->conexion() );

	my $query_stmt = "SELECT * ";
	$query_stmt .= " FROM igo_draftports";
	
	
	my $query_rec = $query->queryrecord($query_stmt);
	
print $query_rec->{'portname'};	