#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use Std::Config;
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

my $conexionbd = Std::BD->conecto(); 
my $conexionbdRemCRM = Std::BD->conectoRemotoCRM();

##my $PathErrores = "C:\\Perl\\";
my $PathErrores = "//isaglobal-FS01/Interfaz-CRM-ISA/Prod/Errores/";

my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
my $obj_hora  = Std::Hora->new();  #Incializo Objeto fecha con Hora Actual
 

my $fecha 	= $obj_fecha->getFecha('%Y%m%d');
my $hora 	= $obj_hora->getHora('%H%M');
my $cathora = substr($hora,0,3);


##my $fileName = "Comprobantes_" . $fecha . "_" . $cathora . "*.csv";
my $fileName = "Comprobantes_" . $fecha . "_" . $cathora . "044.csv";
my $pathCompleto = $PathErrores . $fileName;

##$Std::Config::debugging_digikol->ShowOnDebug('Archivo: ' . $pathCompleto . ' ... <br>');
my $ind = 0;
my $arreglo;
### Abro archivo de error
open(F_ERRORES, $pathCompleto )|| die "lo siento, no puedo encontrar " . $pathCompleto . "\n";   
while(<F_ERRORES>)               
{                             

	my @linea = split(",", $_);  # la variable especial $_ contiene la línea actual
	
	my $nro_registro 		= $linea[12];
	my $desc_error   		= $linea[13];
	my $significado_error	= $linea[14];
	$desc_error 	 		=~ s/"//ig;
	
	my $query      = Std::Query->new( $conexionbdRemCRM->conexion() );

	my $query_stmt = "SELECT * ";
	$query_stmt .= " FROM comp_ComprobantesReclamados";
	$query_stmt .= " WHERE id_compReclamado = '" . $nro_registro . "' ";
	
	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Genero un array con todos los errores.
	#=======================================
	$arreglo->[$ind]{'id_sucursal'} 		= $query_rec->{'id_sucursal'};
	$arreglo->[$ind]{'nro_ext_operacion'} 	= $query_rec->{'nro_ext_operacion'};
	$arreglo->[$ind]{'t_comp'} 				= $query_rec->{'t_comp'};
	$arreglo->[$ind]{'n_comp'} 				= $query_rec->{'n_comp'};
	$arreglo->[$ind]{'fecha_emis'} 			= $query_rec->{'fecha_emis'};
	$arreglo->[$ind]{'cod_provee'} 			= $query_rec->{'cod_provee'};
	$arreglo->[$ind]{'importe_usd'} 		= $query_rec->{'importe_usd'};
	$arreglo->[$ind]{'error_desc'} 			= $desc_error ;
	
	$ind ++;
	
					
}			
close(F_ERRORES);

if ( $ind )
{
	my %mail = (
         from => 'disbursements@isa-agents.com.ar',
         to => 'disbursements@isa-agents.com.ar',
		 ###to => 'desarrolloisa@isa-agents.com.ar',
		 ###cc => 'desarrolloisa@isa-agents.com.ar',
		 subject => 'Test ** Interfaz CRM - ERRORES!!! - Revisar ',
    );


	##my $boundary = "====" . time() . "====";
	###$mail{'content-type'} = "multipart/mixed; boundary=\"$boundary\"";

	my $message = "\nBuen día DA, \n\nLos siguientes comprobantes no pudieron ingresar al CRM : \n\n " ;
					
	for ( my $i=0;	$i< $ind; $i++)
	{
			my $proveedor_aux = Ope::Prestador->new($conexionbd->conexion());
			
			
			$proveedor_aux->getDatosFromCod( $arreglo->[$i]{'id_sucursal'}, $arreglo->[$i]{'cod_provee'});
						
			$message .= $arreglo->[$i]{'nro_ext_operacion'} . ' : ' . $arreglo->[$i]{'t_comp'} . 
						'-'  . $arreglo->[$i]{'n_comp'} . '  ---> ' . $proveedor_aux->getProperty('descripcion') . 
						"\n\t\t ERROR: " . $arreglo->[$i]{'error_desc'} . "\n" ;
	}	
	
	$message .= "\n Cualquier duda o inquietud comunicarse con Sistemas.\nGracias!.";	
					
						
	
	
$mail{body} = <<END_OF_BODY;
$message
$mail{body}
END_OF_BODY

###$mail{Smtp} = 'isaglobal-ex01.isa-agents.com.ar';
$mail{Smtp} = '10.32.2.4';
###$mail{Smtp} = 'smpt.digikol.com.ar';
sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";
} else { 
	print " No hay nada para informar";
}	


	
exit 1;

