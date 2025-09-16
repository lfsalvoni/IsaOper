#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);
use CGI;
use Std::Config;
use Std::Numero;
use Number::Format;
use Seg::Permisos;
use File::Copy;
use Mail::Sendmail;
use PDF::API2;
use utf8;
use Encode;
use Ope::Config;
use Tango::Config;

use CGI::Carp qw(fatalsToBrowser);
print "Content-type: text/html\n\n";
###use diagnostics;
use warnings;
use REST::Client;
use JSON;
use Data::Dumper;
use MIME::Base64;





my $conexionbd = Std::BD->conecto(); 


my $object				= shift;


my $queryst="";
$queryst.= "select 
p.cod_clasif, REPLACE((RAZON_SOCI + ' (' + p.COD_CLIENT COLLATE Modern_Spanish_CI_AI + ')'), CHAR(13)+CHAR(10), '') as desc_cliente,
LEYENDA_5 AS buque,
p.NRO_PEDIDO,
LEYENDA_2 AS puerto,
p.fecha_ingreso, p.hora
from isa_2005_solo_informes.dbo.gva21 p
join isa_2005_solo_informes.dbo.gva03 l on p.nro_pedido = l.nro_pedido
LEFT join isa_2005_solo_informes.dbo.gva14 c on p.cod_client = C.cod_client

where p.estado = 2 and l.cod_articu = 'FEE'

 

AND p.fecha_ingreso > '20240715'



order by FECHA_INGRESO, hora desc ";

my $query		= Std::Query->new($conexionbd->conexion());
$query->querymultiple($queryst);
my $arreglo	= $query->getfilas();
my $cant   	= $query->getcantfilas();

my $destinatario = 'receivable@isa-agents.com.ar';

my %mail = (
        from => 'desarrolloisa@isa-agents.com.ar',
        to => $destinatario,
		cc => 'rdemarchi@isa-agents.com.ar, disbursements@isa-agents.com.ar',
		subject => 'Nuevos pedidos',
	    'Content-Type' => 'text/html; charset="iso-8859-1"',

   );

my $message;
if ($cant > 0){
	    $message .= "<table border='1'>
                    <tr>
                        <th>Nro Ope</th>
                        <th>Cliente</th>
                        <th>Buque</th>
                        <th>Nro Pedido</th>
                        <th>Puerto</th>
                        <th>Fecha Ingreso</th>
                    </tr>";
					
	for (my $x=0; $x<$cant; $x++){
	
	    my $fecha_ingreso = $arreglo->[$x]->{'fecha_ingreso'};
		my $hora = $arreglo->[$x]->{'hora'};
	
		my ($fecha) = $fecha_ingreso =~ /^(\d{4}-\d{2}-\d{2})/;
	
		my ($yyyy, $mm, $dd) = split('-', $fecha);
		my $fecha_formateada = "$dd-$mm-$yyyy";
	
		my ($hh, $mi, $ss) = $hora =~ /(\d{2})(\d{2})(\d{2})/;
		my $hora_formateada = "$hh:$mi:$ss";
	
		my $fecha_hora_final = "$fecha_formateada $hora_formateada";
        $message .= "<tr>
                        <td>".$arreglo->[$x]->{cod_clasif}."</td>
                        <td>".$arreglo->[$x]->{desc_cliente}."</td>
                        <td>".$arreglo->[$x]->{buque}."</td>
                        <td>".$arreglo->[$x]->{NRO_PEDIDO}."</td>
                        <td>".$arreglo->[$x]->{puerto}."</td>
                        <td>".$fecha_hora_final."</td>
                    </tr>";	
	}
}else{
	
	$message .= "\nNo hay nuevos pedidos." ;
	
}
$mail{body} = <<"END_OF_BODY";
<!DOCTYPE html>
<html>
<head>
    <style>
        table {
            width: 100%;
            border-collapse: collapse;
        }
        table, th, td {
            border: 1px solid black;
        }
        th, td {
            padding: 10px;
            text-align: left;
        }
    </style>
</head>
<body>
$message
</body>
</html>
END_OF_BODY


$mail{Smtp} = '10.32.2.4';
$mail{contenttype} = "text/html"; # Asegura que el tipo de contenido sea HTML

sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";

print "<p>Tarea ejecutada.</p>";
