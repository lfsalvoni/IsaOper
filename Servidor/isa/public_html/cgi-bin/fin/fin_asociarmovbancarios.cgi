#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - MOVIMIENTOS BANCARIOS
# Release : Luciano Salvoni
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use POSIX;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cmp::Config;
use Ope::Config;
use Ope::Operacion;
use Ope::Prestador;
use Ope::Certificado;
use Ope::Buque;
use Fin::MovimientoBancario;
use Fin::Config;
use Std::HTMLObject;
use Seg::ABM;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use Excel::Writer::XLSX;
use MIME::Base64;


my $conexionbd = Std::BD->conecto();

##my $usuario = Seg::Usuario->new($conexionbd->conexion());
##$usuario->getsesion();

##my $grupo_usu	 = $usuario->getGrupoUsuario();	

 


my $mov_vta_aux = Fin::MovimientoBancario->new($conexionbd->conexion());

my $param 	= Std::Parametros->new();
my $proceso	= $ARGV[0]; 

(my $arreglo_suc, my $cant_suc) = $mov_vta_aux->getSucursales();

for (my $x_suc=0; $x_suc<$cant_suc; $x_suc++)
{
	my $id_sucursal = $arreglo_suc->[$x_suc]{'id_sucursal'};
	
	
	(my $arreglo, my $cant) = $mov_vta_aux->recInterfazMovVtas($id_sucursal,$proceso);
	
	if ($cant > 0){
	
		for (my $x=0; $x<$cant; $x++)
		{
			my $result 	= "";
			my $destinatario = "";
			
			($result, $destinatario) = $mov_vta_aux->existeCodClasif($id_sucursal,$arreglo->[$x]{'ncomp_in_v'});
			
			
			if ($result){
				$mov_vta_aux->updateInterfazMovVtasErr($arreglo->[$x]{'id_proceso'},$id_sucursal,$arreglo->[$x]{'ncomp_in_v'},$result, $destinatario);
				next;
			}
			
			 
			(my $arch_origen, $result) = eval {$mov_vta_aux->generarArchivoOrigen($mov_vta_aux->getProperty('imagenpdf'),$id_sucursal,$arreglo->[$x]{'id_proceso'},$mov_vta_aux->getProperty('cod_clasif'))};
			
			if ($@){
				$result .= "Se produjo un error al unir los archivos pdf, contacte al administrador.";
			}
			
			if ($result){
				$mov_vta_aux->updateInterfazMovVtasErr($arreglo->[$x]{'id_proceso'},$id_sucursal,$arreglo->[$x]{'ncomp_in_v'},$result, $destinatario);
				next;
			}
			
			 
			$mov_vta_aux->updateInterfazMovVtasOk($arreglo->[$x]{'id_proceso'},$id_sucursal,$arch_origen,$mov_vta_aux->getProperty('cod_clasif'));
			next;
		}
		
			
		$mov_vta_aux->envioLogError($id_sucursal, $arreglo_suc->[$x_suc]{'nombre_sucursal'} );
	
	}
}

print "Fin del proceso";


1;