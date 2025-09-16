#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::OC;
use Tango::Recibo;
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
use Ope::Cliente;
use Ope::Buque;
use Ope::Operacion;
use Ope::Calculos;
use Std::HTMLObject;
#=================================================================================
my $cod_provee = '130018';
my $t_comp 	= 'N/C';
my $n_comp 	= 'A000100006096';
my $fecha_ok 	= '07-10-2009'; 		# dd-mm-yyyy
#=================================================================================

print "Content-type: text/html\n\n";

my $conexionbd 	= Std::BD->conecto(); 
my $queryupdates	= Std::Query->new($conexionbd->conexion());

my $query_ini="select *
			from isa_comprobantes_cpa_tango
			where t_comp='" . $t_comp . "'
			and n_comp = '" . $n_comp . "'
			and cod_provee = '" . $cod_provee . "'";

my $queryncomp		= Std::Query->new($conexionbd->conexion());
my $comprobante 	= $queryncomp->queryrecord($query_ini);

print "<BR>Ejecuto: " . $query_ini;
print "<BR>Obtengo: " . $comprobante->{'NCOMP_IN_C'};


my $queryupdate_ini="	update isa_comprobantes_cpa_tango 
							set fecha_cont = '" . $fecha_ok . "' , 
							    fecha_emis=  '" . $fecha_ok . "' 
							where ncomp_in_c = " . $comprobante->{'NCOMP_IN_C'};

print "<BR>Ejecuto: " . $queryupdate_ini;

$queryupdates->ejecuta($queryupdate_ini);

my $queryupdate_rengl="	update isa_nc_rengl_tango
							set fecha_mov =  '" . $fecha_ok . "' 
							where ncomp_in_c = " . $comprobante->{'NCOMP_IN_C'};

print "<BR>Ejecuto: " . $queryupdate_rengl;
$queryupdates->ejecuta($queryupdate_rengl);			


