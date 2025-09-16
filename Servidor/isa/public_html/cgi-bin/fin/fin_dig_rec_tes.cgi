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


my $mov_vta_aux = Fin::MovimientoBancario->new($conexionbd->conexion());

my $param 	= Std::Parametros->new();

(my $arreglo_suc, my $cant_suc) = $mov_vta_aux->getSucursales();

for (my $x_suc=0; $x_suc<$cant_suc; $x_suc++)
{
	my $id_sucursal = $arreglo_suc->[$x_suc]{'id_sucursal'};
	
	
	(my $arreglo, my $cant) = $mov_vta_aux->recInterfazRecTes($id_sucursal);
	
	if ($cant > 0){
	
		for (my $x=0; $x<$cant; $x++)
		{
			my $result 	= "";
			
			my $cod_comp = 'REC';
			
						 
			$mov_vta_aux->setProperty('t_comp_tango', $cod_comp );  
			$mov_vta_aux->setProperty('n_comp_tango', $arreglo->[$x]{'n_comp'} );  
			$mov_vta_aux->setProperty('fecha_emis_tango', $arreglo->[$x]{'fecha_creacion'} );
			$mov_vta_aux->setProperty('id_proceso', $arreglo->[$x]{'id_proceso'} );
			
			$result = $mov_vta_aux->checkComprobanteExist($id_sucursal);
			
			if ($result){
				$mov_vta_aux->updateInterfazResTesErr($arreglo->[$x]{'id_proceso'},$id_sucursal,$arreglo->[$x]{'id_sba04'},$result,$arreglo->[$x]{'procesado'});
				next;
			}
			
			
			(my $arch_origen, $result) = eval {$mov_vta_aux->aplicarPlantillaPdf($id_sucursal,$arreglo->[$x]{'id_proceso'})};

			if ($@){
				$result .= "Se produjo un error al unir los archivos pdf, contacte al administrador.";
			}
			
			if ($result){

				$mov_vta_aux->updateInterfazResTesErr($arreglo->[$x]{'id_proceso'},$id_sucursal,$arreglo->[$x]{'id_sba04'},$result,$arreglo->[$x]{'procesado'});
				next;
			}
			

			$mov_vta_aux->updateInterfazRecTesOk($arreglo->[$x]{'id_proceso'},$id_sucursal,$arch_origen);

			next;
		}
		
		$mov_vta_aux->envioLogRecTesError($id_sucursal, $arreglo_suc->[$x_suc]{'nombre_sucursal'} );
		
	}
}

print "Fin del proceso";


1;