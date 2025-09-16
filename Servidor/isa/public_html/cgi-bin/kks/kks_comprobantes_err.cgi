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
		
		my $tempform = Std::Template->new();

		$tempform->setruta($Kks::Config::formcomprobanteserr);
		$tempform->setheaderhtml(0);

		my $camposform;
 		
		$camposform->{'txt_errores'}   .= $mensaje;

		$camposform->{'action_form'} = $Kks::Config::cgikkscmperr . "?action=xls";

		(my $arreglo, my $cant) = compErroneosCab();
		
		my $grilla_err = &listoCmpErroneos($arreglo, $cant);
		
		if ($cant > 0){
		
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Descargar Excel');
			$camposform->{'boton'} 	= $campoaux->gethtml();
		}else{
			$camposform->{'boton'} 	= '';
		}
		
		$camposform->{'grilla_err'}	= $grilla_err;
				
		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
	
	}
	elsif ($action eq "xls")
	{
		my $tempform = Std::Template->new();
		
		my $file = generateXlsErr();		
		
		$pantalla= "Se ha generado el archivo excel<br><a target=_blank href=\"" . $Ope::Config::dirarchivosexcel   . $file .  "\"><br>Descargar</a>.";
		
	}else {
		$pantalla = "Acción Inválida";
	}
		 
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario); 
	$mensaje->settitulo('Listado comprobantes Krikos err&oacute;neos');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub compErroneosCab()
{
    ##my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), 1);##Sucursal ISA
	
	my $fechaaux = Std::Fecha->new();

	##hay un proveedor que esta 2 veces con el mismo cuit en la tabla de proveedores, y que como cod_provee tiene C_SI, por eso lo excluyo del join		
	$queryst.= "SELECT *, case when c.n_comp is not null then c.n_comp COLLATE Modern_Spanish_CI_AS else k.n_comp_tango end as numero_comprobante, c.RG_3685_COMPROBANTE_COMPRAS as tipo_comp_afip,  p.nom_provee +' (' + k.cuitEmisor COLLATE Latin1_General_BIN + ')' as proveedor, c.estado_unidades as estado_tango, ".$fechaaux->getSqlServerSelect('c.fecha_emis', 'fecha_emis') . "
				FROM krikos k
				left JOIN " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablaproveedores ." p ON k.cuitEmisor = replace(p.n_cuit, '-', '') COLLATE Latin1_General_BIN and p.cod_provee <> 'C_SI'
				left JOIN " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablacomprobantescpa ." c on k.n_comp_tango = c.n_comp COLLATE Modern_Spanish_CI_AS 
				and k.tipo_comp_tango COLLATE Latin1_General_BIN = c.t_comp COLLATE Latin1_General_BIN
				and c.cod_provee = p.cod_provee and fecha_emis > '2021-01-09'
				
				where k.id not in (
					SELECT k.id
					FROM krikos k
					JOIN " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablaproveedores ." p ON k.cuitEmisor = replace(p.n_cuit, '-', '') COLLATE Latin1_General_BIN  and p.cod_provee <> 'C_SI'
					JOIN " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablacomprobantescpa ." c on k.n_comp_tango = c.n_comp COLLATE Modern_Spanish_CI_AS
					and k.tipo_comp_tango COLLATE Latin1_General_BIN = c.t_comp COLLATE Latin1_General_BIN
					and k.codTipoCmp = c.RG_3685_COMPROBANTE_COMPRAS
					and c.cod_provee = p.cod_provee
					--and c.estado in ('IMP','CAN')
				) AND estadoCtaCte = 'Modificable' AND k.estado = 'Recepcionado'
					";
	
	$queryst.=" ORDER BY proveedor, codCtaCte, prefijoCmp, nroCmp ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Listado krikos erroneos: ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();		   
	my $cant	= $query->getcantfilas();
	
	
	return ($arreglo, $cant);  
}

sub listoCmpErroneos(){
    
    my $arreglo 	= shift;
    my $cant    	= shift;
    
    my $listado_html	="";

	$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	#==== Headers de las columnas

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
	
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_status');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Error');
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
				$listado_html .= "<tr>\n";

				#==== Detalle de las Columnas
				my $error;
				my $n_comp_tango = $arreglo->[$x]{'n_comp_tango'};
				
				##$error = "es:  ".$arreglo->[$x]{'codTipoCmp'}."y es: ".$arreglo->[$x]{'tipo_comp_afip'};
				if ($arreglo->[$x]{'codTipoCmp'} ne $arreglo->[$x]{'tipo_comp_afip'}){
					$error = "No coincide el tipo de comprobante afip";
				}
				
				my $chequera;
				
				if ($arreglo->[$x]{'ID_CPA04'}){
					$chequera = &getChequera($arreglo->[$x]{'n_comp_tango'},$arreglo->[$x]{'tipo_comp_tango'},$arreglo->[$x]{'cuitEmisor'},$arreglo->[$x]{'codTipoCmp'});
				}else{
					$error = "El Comprobante no se encuentra cargado en Tango";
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
				
				my $t_comp;
				if ($arreglo->[$x]{'prefijoCmp'} eq 'FC'){
					$t_comp = "FAC";
				}elsif ($arreglo->[$x]{'prefijoCmp'} eq 'NC'){
					$t_comp = "N/C"
				}elsif ($arreglo->[$x]{'prefijoCmp'} eq 'ND'){
					$t_comp = "N/D"
				}
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','ctacte_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$t_comp.".".$arreglo->[$x]{'numero_comprobante'});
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
								
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_status_' . $x);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',"<b style='color:red;'>".$error."</b>");
				my $atributos=undef;
				$atributos->{'style'}='text-align: left;';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
			    $listado_html .= "</tr>\n";

			}

		    $listado_html .= "</table>\n";

			if ($cant == 0)
				{$listado_html = "<span class=\"celdatextoresaltado\">No hay comprobantes err&oacute;neos.<br><br></span>";}
			
	return $listado_html;
		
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


sub generateXlsErr() 
{
	my $arreglo_listado	= shift;
	my $cantprov 		= shift; 
	my $fd				= shift;
	my $fh				= shift;
	my $cotiz_propon	= shift;

   
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "krikos_err" . $$ . ".xlsx";
	
	open F_LOG, "> ../../log/krikos_err.log ";
	
	# Creo el Archivo Excel  
	   # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();
		
	$worksheet->set_paper(9);
	$worksheet->set_landscape(); 
	$worksheet->fit_to_pages( 1, 0 );
	$worksheet->set_margin_right(0);
	$worksheet->set_margin_left(0);
	##$worksheet->print_area( 'A:N' );
	
		
	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 40);
	$worksheet->set_column(1, 1, 40);
	$worksheet->set_column(2, 2, 40);
	$worksheet->set_column(3, 3, 40); # cBU
	$worksheet->set_column(4, 4, 40);  # Moneda
	$worksheet->set_column(5, 5, 40);  # TCOMP
	$worksheet->set_column(6, 6, 40);
	$worksheet->set_column(7, 7, 40);
	$worksheet->set_column(8, 8, 40);
	$worksheet->set_column(9, 9, 40);
	$worksheet->set_column(10, 10, 40);
	$worksheet->set_column(11, 11, 40);
		
		
	# Agrego el Encabezado
	# Create a format for the column headings
	my $header = $workbook->add_format();
	$header->set_bold();
	$header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');
	
	# Create a format for the stock price
	my $f_price_head = $workbook->add_format();
	$f_price_head->set_bold();
	$f_price_head->set_size(12);
	$f_price_head->set_align('right');
	$f_price_head->set_num_format('#,##0.000000');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
	# Create a format for the stock price
	my $f_price_head_red = $workbook->add_format();
	$f_price_head_red->set_bold();
	$f_price_head_red->set_size(12);
	$f_price_head_red->set_align('right');
	$f_price_head_red->set_num_format('#,##0.00000000');
	$f_price_head_red->set_border(2);
	$f_price_head_red->set_border_color('black');
	$f_price_head_red->set_bg_color('silver');
	$f_price_head_red->set_bg_color('red');
		
	# Create a format for the stock price
	my $f_text = $workbook->add_format();
	$f_text->set_size(12);
	$f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');
	
	# Create a format for the stock price
	my $f_text_red = $workbook->add_format();
	$f_text_red->set_size(12);
	$f_text_red->set_align('left');
	$f_text_red->set_border(1);
	$f_text_red->set_color('red');

	# Create a format for the stock price
	my $f_price_red = $workbook->add_format();
	$f_price_red->set_size(12);
	$f_price_red->set_align('right');
	$f_price_red->set_num_format('#,##0.00000000');
	$f_price_red->set_border(1);
	$f_price_red->set_border_color('black');
	$f_price_red->set_color('red');
	
	# Create a format for the stock price
	my $f_price = $workbook->add_format();
	$f_price->set_size(12);
	$f_price->set_align('right');
	$f_price->set_num_format('#,##0.000');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

	
	# Create a format for the stock price
	my $f_entero = $workbook->add_format();
	$f_entero->set_size(12);
	$f_entero->set_align('right');
	$f_entero->set_num_format('#,##0');
	$f_entero->set_border(1);
	$f_entero->set_border_color('black');

	 		
	# Create a format for the stock volume
	my $f_date = $workbook->add_format();
	$f_date->set_size(12);
	$f_date->set_align('left');
	$f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
		
		
	my $head_line = 0;
	

	$worksheet->write($head_line, 0, 'PROVEEDOR', 				$header);
	$worksheet->write($head_line, 1, 'NUMERO DE COMPROBANTE', 	$header);
	$worksheet->write($head_line, 2, 'NUMERO DE CTACTE', 		$header);
	$worksheet->write($head_line, 3, 'FECHA EMISION	', 			$header);
	$worksheet->write($head_line, 4, 'MONEDA',					$header);
	$worksheet->write($head_line, 5, 'MONTO',					$header);
	$worksheet->write($head_line, 6, 'SALDO',					$header);
	$worksheet->write($head_line, 7, 'ESTADO TANGO', 			$header);
	$worksheet->write($head_line, 8, 'FORMA DE PAGO', 			$header);
	$worksheet->write($head_line, 9, 'ERROR'	, 				$header);
	
			
	(my $arreglo, my $cant) = compErroneosCab();

	my $rec_line = $head_line + 1;	
	
	for (my $x=0; $x < $cant; $x++)
	{

		#==== Detalle de las Columnas
		my $error;
		my $n_comp_tango = $arreglo->[$x]{'n_comp_tango'};
		
		##$error = "es:  ".$arreglo->[$x]{'codTipoCmp'}."y es: ".$arreglo->[$x]{'tipo_comp_afip'};
		if ($arreglo->[$x]{'codTipoCmp'} ne $arreglo->[$x]{'tipo_comp_afip'}){
			$error = "No coincide el tipo de comprobante afip";
		}
		
		my $chequera; 
		
		if ($arreglo->[$x]{'ID_CPA04'}){
			$chequera = &getChequera($arreglo->[$x]{'n_comp_tango'},$arreglo->[$x]{'tipo_comp_tango'},$arreglo->[$x]{'cuitEmisor'},$arreglo->[$x]{'codTipoCmp'});
		}else{
			$error = "El Comprobante no se encuentra cargado en Tango";
		}
		
		my $t_comp;
		if ($arreglo->[$x]{'prefijoCmp'} eq 'FC'){
			$t_comp = "FAC";
		}elsif ($arreglo->[$x]{'prefijoCmp'} eq 'NC'){
			$t_comp = "N/C"
		}elsif ($arreglo->[$x]{'prefijoCmp'} eq 'ND'){
			$t_comp = "N/D"
		}
				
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

		my $numero = Std::Numero->new($arreglo->[$x]{'saldo'} );
		my $saldo= $numero->FormatoNumero('MONEDA',3);			

		$worksheet->write($rec_line, 0,  $arreglo->[$x]{'proveedor'}, 						$f_text);
		$worksheet->write($rec_line, 1,  $t_comp.".".$arreglo->[$x]{'numero_comprobante'}, 	$f_text);
		$worksheet->write($rec_line, 2,  $arreglo->[$x]{'codCtaCte'}, 						$f_text);
		$worksheet->write($rec_line, 3,  $arreglo->[$x]{'fecha_emis'} , 					$f_text);
		$worksheet->write($rec_line, 4,  $moneda, 											$f_text);
		$worksheet->write($rec_line, 5,  $monto , 											$f_price);
		$worksheet->write($rec_line, 6,	 $saldo, 											$f_price);	
		$worksheet->write($rec_line, 7, $arreglo->[$x]{'estado_tango'}, 					$f_text);	
		$worksheet->write($rec_line, 8, $chequera, 											$f_text);	
		$worksheet->write($rec_line, 9,  $error , 											$f_text);
		
			
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
	$rec_line += 1;
	
	
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución kks_comprobantes_err.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

}

1;