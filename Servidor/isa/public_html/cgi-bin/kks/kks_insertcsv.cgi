#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - INTERFAZ UPDATE
# Release : Luciano Salvoni
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use POSIX;
use Std::Config;
use File::Copy;
use Kks::Config;
use File::Basename;
 
my $filename; 
my @files = glob ($Kks::Config::afip_file.'/*.csv'); 
foreach my $file (@files) {
	$filename = basename($file);
}


my $original_file = $Kks::Config::folder_afip_file.$filename;

my $new_file = $Kks::Config::insert_file;

copy($original_file,$new_file) or die "Copy failed: file ".$filename."  in folder ".$Kks::Config::afip_file." and from ".$original_file." to ".$new_file." ";

my $file = $new_file;

my $conexionbd = Std::BD->conectoApache();

my $query= Std::Query->new($conexionbd->conexion());

my $txt_errores;

$query->inittran(); 


my $txt_query = " 
			TRUNCATE TABLE isa.dbo.krikos_temp;

			BULK INSERT isa.dbo.krikos_temp
			FROM '".$file."'
			WITH
			(
				FIRSTROW = 2, -- la primera es la cabecera
				FIELDTERMINATOR = ';', -- viene separado por punto y coma
				ROWTERMINATOR = '\n',   -- cada salto de linea es una nueva row
				TABLOCK
			);
			
			TRUNCATE TABLE isa.dbo.krikos;
			
			INSERT INTO isa.dbo.krikos (prefijoAccion, prefijoCmp, cuitEmisor, codTipoCmp, ptovta, nroCmp, acepta, codigoRechazo, justificacionRechazo, tipoCancelacion, cancelaCompensacion, cancelaCheque, cancelaTransferencia, cancelaCesion, cancelaOtrosBCRA, retencionNacPorcentaje, retencionNacImporte, retencionNacMotivo, retencionProvPorcentaje, retencionProvImporte, retencionProvMotivo, retencionMunPorcentaje, retencionMunImporte, retencionMunMotivo, importeRetenciones, ajusteOperacionCodigo, ajusteOperacionImporte, importeEmbargos, importeCancelado, saldoAceptado, cotizacionMonedaUlt, codCtaCte, fechaPeticionAFIP, estadoCtaCte, fechaHoraEstadoCtaCte, saldo, esAnulacion, esPostAceptacion, razonSocialEmisor, cuitReceptor, razonSocialReceptor, desTipoCmp, estado, fechaHoraEstadoCmp, fechaEmision, fechaPuestaDispo, fechaVenPago, fechaVenAcep, codMoneda, importeTotal, cotizacionMoneda, CBUEmisor, aliasEmisor, tipoAcep, fechaHoraAcep, fechaInfo, idPagoAgtDptoCltv, CBUAgtDptoCltv, referenciasComerciales, informaCBU, CBUComprador, opcionTransferencia)
			SELECT * FROM isa.dbo.krikos_temp;
			
			";
			
    

$txt_errores .= $query->ejecutatran($txt_query);


my $txt_query = "";
$txt_query = " INSERT INTO isa.dbo.krikos_log_csv (fecha_proceso_csv, filename)"; 
$txt_query .= " VALUES (getdate(), '".$filename."'); ";
	

$txt_errores .= $query->ejecutatran($txt_query);

if ($txt_errores){
	$query->rollbacktran();
}else{
	
	my $hist_file = $Kks::Config::hist_folder.$filename;
	move($original_file, $hist_file) or die "No se pudo mover el archivo: ".$original_file." a ".$hist_file." $!";
	unlink $new_file;
	
	$query->committran(); 
	
	my $txt_query = " SELECT * from krikos ";
	
	$query->querymultiple($txt_query);
	my $arreglo	= $query->getfilas();		   
	my $cant	= $query->getcantfilas();
	
	for (my $x=0; $x<$cant; $x++) {
		
		##me fijo que letra corresponde segun el codTipoCmp
		my $letra;
		if ($arreglo->[$x]{'codTipoCmp'} eq '201' or $arreglo->[$x]{'codTipoCmp'} eq '202' or $arreglo->[$x]{'codTipoCmp'} eq '203' ){
			$letra = 'A';
		}elsif ($arreglo->[$x]{'codTipoCmp'} eq '211' or $arreglo->[$x]{'codTipoCmp'} eq '212' or $arreglo->[$x]{'codTipoCmp'} eq '213' ){
			$letra = 'C';
		}
		
		##Le sumo 100000 al punto de venta y luego quito el primer caracter, de esta forma siempre me queda un string de 5 digitos
		my $punto_venta = 100000 + $arreglo->[$x]{'ptovta'};	
		$punto_venta = substr($punto_venta, 1);	
		
		##Le sumo 100000000 al nroCmp y luego quito el primer caracter, de esta forma siempre me queda un string de 8 digitos
		my $nro_comp = 100000000 + $arreglo->[$x]{'nroCmp'};	
		$nro_comp = substr($nro_comp, 1);	
		
		my $n_comp_tango = $letra.$punto_venta.$nro_comp;
		
		my $tipo_comp_tango;
		
		if ($arreglo->[$x]{'prefijoCmp'} eq 'FC'){
			$tipo_comp_tango = 'FAC';
		}elsif ($arreglo->[$x]{'prefijoCmp'} eq 'NC'){
			$tipo_comp_tango = 'N/C';
		}elsif($arreglo->[$x]{'prefijoCmp'} eq 'ND'){
			$tipo_comp_tango = 'N/D';
		}
		
		
		my $txtconsulta = "";
		$txtconsulta = " UPDATE krikos SET n_comp_tango = '".$n_comp_tango."', tipo_comp_tango = '".$tipo_comp_tango."' where id = '".$arreglo->[$x]{'id'}."' "; 
		
		$query->ejecuta($txtconsulta);	
		
		
	}

	
}

1;