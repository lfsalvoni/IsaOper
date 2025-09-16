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
use Ope::Cliente;
use Fin::MovimientoBancario;
use Fin::Config;
use Std::HTMLObject;
use Seg::ABM;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Kks::Config;
use Text::CSV;
use File::Copy;


my $param 					= Std::Parametros->new();
my $action = $param->getparam("action");;
my $action2 = $param->getparam("action2");;

if (!($action))
	{$action = "listar";}

my $query = "";


my $conexionbd = Std::BD->conecto();
 
my $forminput	= Std::Forms->new();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="kks_comprobantes";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $txt_errores = "";
&PresentoPantalla($action, $txt_errores);
	
exit 1;

# -- --------------------------------------
# -- Funciones
# -- --------------------------------------


sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	
	if ($action eq "listar")
	{	
		my $mensaje;
		
		if ($action2 eq "enviarKrikos"){
		
			my $csv = Text::CSV->new({binary => 1, eol => $/ })
			or die "Failed to create a CSV handle: $!";
			
			$csv->sep(';');
	
			my $timestamp = int(time());
			
			my $filename = $timestamp."_krikos_send.csv";
			my $file = $Kks::Config::csv_file.$timestamp."_krikos_send.csv";
			
			open my $fh, ">:encoding(utf8)", $file or die "failed to create $file: $!";
			
			my(@heading) = ("prefijoAccion","prefijoCmp","cuitEmisor","codTipoCmp","ptovta","nroCmp","acepta","codigoRechazo","justificacionRechazo","tipoCancelacion","cancelaCompensacion","cancelaCheque","cancelaTransferencia","cancelaCesion","cancelaOtrosBCRA","ajusteOperacionCodigo","ajusteOperacionImporte","importeEmbargos","importeCancelado","saldoAceptado","codMoneda","cotizacionMonedaUlt","cancelaLocacionBienesInmuebles");
			$csv->print($fh, \@heading);    # Array ref!
			
			(my $arreglo, my $cant) = compToSend($forminput);
			
			for (my $x=0; $x<$cant; $x++){
				
				my $cancelaTotal;
				my $cancelaCompensacion;
				my $cancelaCheque;
				my $cancelaTransferencia;
				my $cancelaCesion;	
				my $cancelaOtrosBCRA;	
				my $ajusteOperacionCodigo;
				my $cotizacionMonedaUlt;
				my $cancelaLocacionBienesInmuebles;
				my $saldoAceptado;
				my $importeCancelado;
				my $tipoCancelacion;
				my $codMoneda;
				my $chequera;
				
				if ($arreglo->[$x]{'prefijoCmp'} eq 'FC'){
					$cancelaTotal 					= 'CancelaTotal';
					$cancelaCompensacion			= 'N';
					$cancelaCheque          		= 'N';
					$cancelaTransferencia			= 'N';
					$cancelaCesion	        		= 'N';
					$cancelaOtrosBCRA	    		= 'N';
					$cotizacionMonedaUlt			= $arreglo->[$x]{'cotizacionMoneda'};
					$cotizacionMonedaUlt			=~s/\./,/g;
					$cancelaLocacionBienesInmuebles	= 'N';
					$saldoAceptado					= '0';
					$importeCancelado				= $arreglo->[$x]{'saldo'};
					$importeCancelado 				=~s/\./,/g;
					$tipoCancelacion				= 'TOT';
					$codMoneda						= $arreglo->[$x]{'codMoneda'};
					$chequera = &getChequera($arreglo->[$x]{'n_comp_tango'},$arreglo->[$x]{'tipo_comp_tango'},$arreglo->[$x]{'cuitEmisor'},$arreglo->[$x]{'codTipoCmp'});

				}
				

				if ($chequera eq '90'){
					$cancelaTransferencia	= 'S';
				}elsif($chequera eq '80'){
					$cancelaCheque	= 'S';
				}
				
				my(@datarow) = ($cancelaTotal,$arreglo->[$x]{'prefijoCmp'},$arreglo->[$x]{'cuitEmisor'},$arreglo->[$x]{'codTipoCmp'},$arreglo->[$x]{'ptovta'},$arreglo->[$x]{'nroCmp'},'S',$arreglo->[$x]{'codigoRechazo'},$arreglo->[$x]{'justificacionRechazo'},$tipoCancelacion,$cancelaCompensacion,$cancelaCheque,$cancelaTransferencia,$cancelaCesion,$cancelaOtrosBCRA,$ajusteOperacionCodigo,$arreglo->[$x]{'ajusteOperacionImporte'},$arreglo->[$x]{'importeEmbargos'},$importeCancelado,$saldoAceptado,$codMoneda,$cotizacionMonedaUlt,$cancelaLocacionBienesInmuebles);
				$csv->print($fh, \@datarow);    # Array ref!
				
				&updateCmpCancelado($arreglo->[$x]{'id'});

			}
			
			close $fh or die "failed to close $file: $!";
			
			my $upload_file = $Kks::Config::upload_file.$filename;

			$mensaje .= "<span class=\"mensajeok\"><br><br>Se ha generado el archivo para enviar a krikos.</span><br>";
		
		}
		
	
		my $tempform = Std::Template->new();

		$tempform->setruta($Kks::Config::formcomprobantes);
		$tempform->setheaderhtml(0);

		my $camposform;
 		
		$camposform->{'txt_errores'}   .= $mensaje;

		$camposform->{'action_form'} = $Kks::Config::cgikkscmp . "?action2=enviarKrikos";

		(my $arreglo, my $cant) = infoCmpCab();
		
		$camposform->{'FECHA'} = $arreglo->[0]{'fecha_ingreso_data'};
		my $filename = lastFileName();
		$camposform->{'FILENAME'} = $filename;

		my $grilla_ok = &listoCmp($arreglo, $cant);
		
		$camposform->{'grilla_ok'}	= $grilla_ok;
		
		if ($cant > 0){
		
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Generar archivo');
			$camposform->{'boton'} 	= $campoaux->gethtml();
		}
		else{
			$camposform->{'boton'} 	= '';
		}
		
		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
	
	}else {
		$pantalla = "Acción Inválida";
	}
		 
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario); 
	$mensaje->settitulo('Listado comprobantes Krikos');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}


sub infoCmpCab()
{
    ##my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), 1);##Sucursal ISA
	
	my $fechaaux = Std::Fecha->new();
			
	$queryst.= "SELECT k.* , ".$fechaaux->getSqlServerSelect('fecha_ingreso_data', 'fecha_ingreso_data') . " , c.n_comp, p.nom_provee +' (' + k.cuitEmisor COLLATE Latin1_General_BIN + ')' as proveedor, c.mon_cte as moneda, c.importe_to, c.unidades, c.estado_unidades as estado_tango, ".$fechaaux->getSqlServerSelect('c.fecha_emis', 'fecha_emis') . "
				FROM krikos k
				JOIN " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablaproveedores ." p ON k.cuitEmisor = replace(p.n_cuit, '-', '') COLLATE Latin1_General_BIN  and p.cod_provee <> 'C_SI'
				JOIN " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablacomprobantescpa ." c on k.n_comp_tango = c.n_comp COLLATE Modern_Spanish_CI_AS and fecha_emis > '2021-01-09'
				and k.tipo_comp_tango COLLATE Latin1_General_BIN = c.t_comp COLLATE Latin1_General_BIN
				and k.codTipoCmp = c.RG_3685_COMPROBANTE_COMPRAS
				and c.cod_provee = p.cod_provee
				and c.estado in ('IMP','CAN')
				where k.cancelado is null AND estadoCtaCte = 'Modificable' AND k.estado = 'Recepcionado'
	
				";
	
	$queryst.=" ORDER BY proveedor, codCtaCte, prefijoCmp, nroCmp ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Listado krikos: ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();		   
	my $cant	= $query->getcantfilas();
	
	
	return ($arreglo, $cant);  
}

sub listoCmp(){
    
    my $arreglo 	= shift;
    my $cant    	= shift;
    
    my $listado_html	="";

	$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"100%\">\n";
	$listado_html .= "<tr>\n";
	
	#==== Headers de las columnas

	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','checkbox');
	$tag->setproperty('name','checkAll');
	$tag->setproperty('id','checkAll');
	$tag->setproperty('value','');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);

	my $atributos=undef;
	$atributos->{'maxlength'}='10';
	
	$tag->setproperty('atributos',$atributos);
	$listado_html .= "<td style='background-color: black'>\n" ; 
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_proveedor');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Proveedor');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nroCmp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','N&uacute;mero de comprobante');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ctate');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','N&uacute;mero de CtaCte');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_emis');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Fecha&nbsp;emisi&oacute;n');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_moneda');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Moneda');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_monto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Monto');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_saldo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Saldo');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado_afip');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Estado Afip');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado_krikos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Estado Krikos');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado_tango');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Estado Tango');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_forma_pago');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Forma de pago');
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	$listado_html .= "</tr>\n";
	
	#==== Campo tipo_cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','h_cant_rec');
	$tag2->setproperty('value',$cant);
	my $atributos=undef;
	$atributos->{'style'}='text-align: right;';
	$tag2->setproperty('atributos',$atributos);
	
	$listado_html .=  $tag2->gethtml() ;
						
	for (my $x=0; $x<$cant; $x++)
			 {
				 
				my $t_comp;
				
				my $chequera;
				
				if ($arreglo->[$x]{'prefijoCmp'} eq 'FC'){
					$t_comp = "FAC";
					$chequera = &getChequera($arreglo->[$x]{'n_comp_tango'},$arreglo->[$x]{'tipo_comp_tango'},$arreglo->[$x]{'cuitEmisor'},$arreglo->[$x]{'codTipoCmp'});
				}elsif ($arreglo->[$x]{'prefijoCmp'} eq 'NC'){
					$t_comp = "N/C"
				}elsif ($arreglo->[$x]{'prefijoCmp'} eq 'ND'){
					$t_comp = "N/D"
				}
				
				$listado_html .= "<tr>\n";
				#==== Detalle de las Columnas
				##Muestro el check solo si es una factura
				if ($arreglo->[$x]{'prefijoCmp'} eq 'FC' and $chequera){
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','checkbox');
					$tag->setproperty('name','check_'.$x);
					$tag->setproperty('id','check_'.$x);
					$tag->setproperty('value',$arreglo->[$x]{'id'});
					
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				
					my $atributos=undef;
					$atributos->{'style'}='text-align: right;';
					
					$tag->setproperty('atributos',$atributos);
					$listado_html .= "<td>\n" ; 
					$listado_html.=$tag->gethtml();	
				}else{
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','check_vacio_' . $x);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content','');
					my $atributos=undef;
					$atributos->{'style'}='text-align: right;';
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				
				}
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','ctacte_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglo->[$x]{'proveedor'});
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
					
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','ctacte_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$t_comp.".".$arreglo->[$x]{'n_comp'});
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','ctacte_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglo->[$x]{'codCtaCte'});
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','ctacte_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglo->[$x]{'fecha_emis'});
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $moneda;
				my $monto;
				
				if ($arreglo->[$x]{'moneda'} eq '1' ) { # 1 es Pesos
					$moneda = "Pesos";
					my $numero = Std::Numero->new($arreglo->[$x]{'importe_to'} );
					$monto=$numero->FormatoNumero('MONEDA',3);
				} else { 
					$moneda = "Dolar";
					my $numero = Std::Numero->new($arreglo->[$x]{'unidades'} );
					$monto=$numero->FormatoNumero('MONEDA',3);
				}

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','ctacte_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$moneda);
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','ctacte_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$monto);
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				
				my $numero = Std::Numero->new($arreglo->[$x]{'saldo'} );
				my $saldo=$numero->FormatoNumero('MONEDA',3);
					
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','t_comp_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$saldo);
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','n_comp_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglo->[$x]{'estadoCtaCte'});
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();


				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cliente_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglo->[$x]{'estado'});
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_comp_tango_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglo->[$x]{'estado_tango'});
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_comp_tango_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$chequera);
				my $atributos=undef;
				$atributos->{'style'}='text-align: right;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
			    $listado_html .= "</tr>\n";
			 }

		    $listado_html .= "</table>\n";

			if ($cant == 0)
				{$listado_html = "<span class=\"celdatextoresaltado\">No hay comprobantes para ser enviados.<br><br></span>";}
			
	return $listado_html;
		
}

sub compToSend() {    
	my $forminput = shift;
    
	my $queryst = "";
    
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), 1);##Sucursal ISA
	
	my $where;
	
	$where .= "0";
	
	for (my $x=0; $x<$forminput->getfield('h_cant_rec'); $x++) { 
	
		if ($forminput->getfield('check_'.$x)){
			
			$where .= ", ". $forminput->getfield('check_'.$x);
			
			(my $arreglo_nc, my $cant_nc) = getNcNd($forminput->getfield('check_'.$x));
			
			for (my $x_nc =0 ; $x_nc<$cant_nc; $x_nc++) { 
			
				$where .= ", ". $arreglo_nc->[$x_nc]{'id'};

			}
			
		}
	
	}
		
	$queryst.= "SELECT *
				FROM krikos k
				where id in (".$where.")
				";
	
	$queryst.=" ORDER BY codCtaCte, prefijoCmp, nroCmp ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query listado a enviar krikos: ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();		   
	my $cant	= $query->getcantfilas();
	
	
	return ($arreglo, $cant);  
}

sub updateCmpCancelado() {
	
	my $id = shift;

	my $query	= Std::Query->new($conexionbd->conexion());
   
	my $queryst="";

    # Actualizo el nuevo valor
    $queryst  =" UPDATE krikos ";
    $queryst .=" SET    cancelado =  1 ";
    $queryst .=" WHERE  id = '".$id."'" ;

	$query->ejecuta($queryst);	
}

sub getChequera () {

	my $n_comp_tango	= shift;
	my $t_comp_tango	= shift;
	my $cuit			= shift;
	my $cod_afip		= shift;

	my $query      = Std::Query->new($conexionbd->conexion());
	my $query_stmt = "";
	my $queryst="";
	$queryst.="  SELECT N_CHEQUERA
					FROM [isa_2005_solo_informes].[dbo].[CPA05] o
					join [isa_2005_solo_informes].[dbo].[cpa04] c on c.n_comp COLLATE Latin1_General_CS_AS = o.N_COMP_FAC COLLATE Latin1_General_CS_AS and c.cod_provee = o.cod_provee
					join [isa_2005_solo_informes].[dbo].[cpa01] p on p.cod_provee = o.cod_provee
					join [isa_2005_solo_informes].[dbo].[sba15] s on s.n_comp_emi = o.n_comp_can
					
					where o.t_comp_can = 'O/P' and c.n_comp COLLATE Modern_Spanish_CI_AS = '".$n_comp_tango."' COLLATE Modern_Spanish_CI_AS and t_comp_fac = '".$t_comp_tango."' and replace(p.n_cuit, '-', '') = '".$cuit."'
					and c.RG_3685_COMPROBANTE_COMPRAS = ".$cod_afip." ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Comprobante.pm --> QUERY CHEQUERA ---> ' . $queryst . ' <br>');

	my $query_rec = $query->queryrecord($queryst);


	my $chequera = $query_rec->{'N_CHEQUERA'};
	
	return $chequera;
	
}


sub getNcNd()
{
    my $id = shift;
     
    my $queryst = "";
    
	$queryst.= "SELECT k.* 
				FROM krikos k
				where k.cancelado is null AND estadoCtaCte = 'Modificable' AND k.estado = 'Recepcionado' and prefijoCmp in ('NC','ND')
				and codCtaCte in (select codCtaCte from krikos where id = '".$id."' )
	
				";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Listado nc nd: ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();		   
	my $cant	= $query->getcantfilas();
	
	
	return ($arreglo, $cant);  
}

sub lastFileName()
{
    ##my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), 1);##Sucursal ISA
	
	my $fechaaux = Std::Fecha->new();
			
	$queryst.= "SELECT TOP 1 filename FROM krikos_log_csv 
				ORDER BY fecha_proceso_csv desc	
				";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Listado krikos: ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($conexionbd->conexion());
	my $query_rec = $query->queryrecord($queryst);


	my $filename = $query_rec->{'filename'};
	
	
	return ($filename);  
}

1;