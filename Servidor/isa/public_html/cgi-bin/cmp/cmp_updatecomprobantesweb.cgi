#!C:\Perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cmp::Config;
use Cmp::Comprobantes_Web;
use Cmp::Usuarios_Web;
use Std::HTMLObject;
#use Spreadsheet::WriteExcel;
#use MIME::QuotedPrint;
#use MIME::Base64;
use Date::Simple('date','today','ymd');



my $conexionbd = Std::BD->conecto(); 


my $query       = Std::Query->new( $conexionbd->conexion() );

##La operacion ADMI22 es la 17878, esta en el config de cmp
my $txtconsulta = "";
$txtconsulta .= " 
UPDATE isa_comprobantes.dbo.cmp_comprobantes_web set cod_estado = 'TA', fecha_modificacion = getdate()
where id_comprobante in (

SELECT id_comprobante

FROM isa_comprobantes.dbo.cmp_comprobantes_web c

JOIN Tsolis.dbo.cpa04 t 
ON  replace(c.cod_tipo_comprobante, 'NC', 'N/C') COLLATE Latin1_General_BIN = t.t_comp COLLATE Latin1_General_BIN  
AND c.nro_comprobante COLLATE Latin1_General_BIN = t.n_comp COLLATE Latin1_General_BIN 
AND c.cod_provee COLLATE Latin1_General_BIN = t.cod_provee COLLATE Latin1_General_BIN

WHERE c.cod_estado = 'PR' and c.operacion = '".$Cmp::Config::op_admi22."' and id_sucursal = '7'
) ";
$Std::Config::debugging_digikol->ShowOnDebug('UPDATE comprobante web --> ' .  $txtconsulta .  " <br>");


my $result = $query->ejecutaReturnFilas($txtconsulta);			

print "Se han actualizado ".$result." comprobantes.";